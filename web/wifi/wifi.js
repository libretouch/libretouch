// Wi-Fi setup over Bluetooth LE, with the Improv protocol:
// https://www.improv-wifi.com/ble/
//
// The speaker takes commands only after pairing. The phone pairs by itself when
// the first one is refused, so the first command may take as long as comparing
// a number does.

const uuid = (number) => `00467768-6228-2272-4663-27747826800${number}`;
const SERVICE = uuid(0);
const ERROR = uuid(2);
const COMMAND = uuid(3);
const RESULT = uuid(4);

const SEND_WIFI = 1;
const SCAN = 4;

const PROBLEMS = {
  3: 'The speaker could not connect. Is the password right, and is the network in range?',
  4: 'The setup on the speaker has ended. Start it again.',
};
const LOST = 'The connection to the speaker was lost. Check that its display still shows the Bluetooth setup, and try again.';
const COMPARE = 'If a number appears, compare it with the display of the speaker, and confirm it here.';

const $ = (id) => document.getElementById(id);

let device = null;
let characteristics = null;
let waiting = null;
let chosen = null;

class Refused extends Error {}

function say(text, kind = '') {
  $('message').textContent = text;
  $('message').className = kind;
  $('message').hidden = !text;
}

function show(...ids) {
  for (const id of ['start', 'networks', 'form', 'done']) $(id).hidden = !ids.includes(id);
}

const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

function settle(action, value) {
  const current = waiting;
  waiting = null;
  if (!current) return;
  clearTimeout(current.timer);
  current[action](value);
}

async function connect() {
  if (characteristics && device.gatt.connected) return;
  characteristics = null;
  const server = await device.gatt.connect();
  const service = await server.getPrimaryService(SERVICE);
  const found = {};
  // One after the other: not every system can do this in parallel.
  for (const id of [ERROR, COMMAND, RESULT]) found[id] = await service.getCharacteristic(id);
  found[ERROR].oncharacteristicvaluechanged = ({ target }) => {
    const code = target.value.getUint8(0);
    if (code) settle('reject', new Refused(PROBLEMS[code] || `The speaker reports error ${code}.`));
  };
  found[RESULT].oncharacteristicvaluechanged = ({ target }) => received(target);
  await found[ERROR].startNotifications();
  await found[RESULT].startNotifications();
  characteristics = found;
}

async function received(characteristic) {
  const current = waiting;
  let { value } = characteristic;
  if (!current || value.byteLength < 2 || value.getUint8(0) !== current.command) return;
  try {
    // A long answer may have been cut off.
    if (value.byteLength < value.getUint8(1) + 3) value = await characteristic.readValue();
    if (waiting === current) settle('resolve', strings(value));
  } catch (error) {
    if (waiting === current) settle('reject', error);
  }
}

function strings(value) {
  const bytes = new Uint8Array(value.buffer, value.byteOffset, value.byteLength);
  const end = Math.min(2 + bytes[1], bytes.length);
  const found = [];
  for (let at = 2; at < end; at += 1 + bytes[at]) {
    found.push(new TextDecoder().decode(bytes.subarray(at + 1, at + 1 + bytes[at])));
  }
  return found;
}

function packet(command, data) {
  const bytes = [command, data.length, ...data];
  return new Uint8Array([...bytes, bytes.reduce((sum, byte) => sum + byte, 0) & 0xff]);
}

async function request(command, data, seconds) {
  await connect();
  const answer = new Promise((resolve, reject) => {
    const timer = setTimeout(() => settle('reject', new Error('no answer')), seconds * 1000);
    waiting = { command, resolve, reject, timer };
  });
  // Also when writing fails first, and nobody waits for the answer.
  answer.catch(() => {});
  try {
    await characteristics[COMMAND].writeValueWithResponse(packet(command, data));
  } catch (error) {
    settle('reject', error);
  }
  return answer;
}

// Some systems refuse the command that made them pair, or connect again after.
async function patiently(command, data, seconds) {
  for (let attempt = 1; ; attempt += 1) {
    try {
      return await request(command, data, seconds);
    } catch (error) {
      console.warn(error);
      if (error instanceof Refused || attempt === 3) throw error;
      await pause(1500);
    }
  }
}

async function look() {
  show();
  say(`Looking for networks… ${COMPARE}`);
  let found;
  try {
    found = await patiently(SCAN, [], 75);
  } catch (error) {
    show('start');
    say(error instanceof Refused ? error.message : LOST, 'error');
    return;
  }
  const networks = [];
  for (let at = 0; at + 2 < found.length; at += 3) {
    networks.push({ ssid: found[at], signal: Number(found[at + 1]), open: found[at + 2] === 'NO' });
  }
  const strength = (signal) => (signal > -60 ? 'strong' : signal > -75 ? 'medium' : 'weak');
  $('list').replaceChildren(
    ...networks.map((network) => row(network, network.ssid, strength(network.signal))),
    row(null, 'Other network…', ''),
  );
  show('networks');
  say('Choose the network that the speaker should use.');
}

function row(network, name, detail) {
  const button = document.createElement('button');
  for (const text of [name, detail]) {
    const part = document.createElement('span');
    part.textContent = text;
    button.append(part);
  }
  button.onclick = () => choose(network);
  const item = document.createElement('li');
  item.append(button);
  return item;
}

function choose(network) {
  chosen = network;
  $('ssid').value = network ? network.ssid : '';
  $('password').value = '';
  $('visible').checked = false;
  $('password').type = 'password';
  $('name').hidden = Boolean(network);
  $('secret').hidden = $('reveal').hidden = Boolean(network?.open);
  show('form');
  say(network ? network.ssid : 'Type the name exactly as it is written.');
  if (!network) $('ssid').focus();
  else if (!network.open) $('password').focus();
}

async function join(event) {
  event.preventDefault();
  const ssid = $('ssid').value;
  if (!ssid) return;
  const encode = (text) => {
    const bytes = new TextEncoder().encode(text);
    return [bytes.length, ...bytes];
  };
  const controls = $('form').querySelectorAll('button, input');
  for (const control of controls) control.disabled = true;
  say(`Connecting to ${ssid}… This can take half a minute.`);
  try {
    const [address] = await patiently(SEND_WIFI, [...encode(ssid), ...encode($('password').value)], 60);
    $('password').value = '';
    device.gatt.disconnect();
    // Only an address of the speaker, whatever it sends.
    const known = /^https:\/\/[0-9.]+$/.test(address || '');
    if (known) $('app').href = address;
    $('app').hidden = !known;
    show('done');
    say(`Done. The speaker is connected to ${ssid}.`, 'success');
  } catch (error) {
    say(error instanceof Refused ? error.message : LOST, 'error');
  }
  for (const control of controls) control.disabled = false;
}

async function find() {
  say('');
  let picked;
  try {
    picked = await navigator.bluetooth.requestDevice({ filters: [{ services: [SERVICE] }] });
  } catch (error) {
    // Closing the list is not a problem; having Bluetooth off is.
    if (error.name !== 'NotFoundError') {
      say('The browser may not use Bluetooth. Check that it is on, and that the browser is allowed to use it.', 'error');
    }
    return;
  }
  if (device !== picked) {
    device = picked;
    characteristics = null;
    device.addEventListener('gattserverdisconnected', () => {
      characteristics = null;
      settle('reject', new Error('disconnected'));
    });
  }
  await look();
}

$('find').onclick = find;
$('again').onclick = look;
$('back').onclick = () => {
  if (!$('list').children.length) return look();
  show('networks');
  say('Choose the network that the speaker should use.');
};
$('form').onsubmit = join;
$('visible').onchange = ({ target }) => {
  $('password').type = target.checked ? 'text' : 'password';
};

if (navigator.bluetooth) show('start');
else $('unsupported').hidden = false;
