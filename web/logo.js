/* Slowly corrupt the ASCII banner.
 *
 * A few of the banner's non-blank characters are replaced by other characters
 * the banner already uses.  Damage and repair run on their own timers, each
 * firing at a random interval, so the two drift in and out of step instead of
 * beating in lockstep.  Repair always takes the oldest damaged character, so
 * the set is a FIFO queue wandering across the logo.
 *
 * The timers are independent but the queue length is not: damage stops at
 * MAX_DAMAGE and repair stops at MIN_DAMAGE, so the queue breathes between the
 * two rather than emptying or swallowing the logo.
 *
 * Only characters are swapped, never added or removed, so the block keeps its
 * shape.
 */
(function () {
  "use strict";

  var MIN_DAMAGE = 3;
  var MAX_DAMAGE = 5;
  var MIN_DELAY = 1000;
  var MAX_DELAY = 3000;

  var pre = document.querySelector(".logo");
  if (!pre) {
    return;
  }

  /* An animated logo is decoration; leave it still for anyone who has asked
   * their system not to animate things. */
  if (
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    return;
  }

  var original = pre.textContent;
  var current = original.split("");

  /* Where a swap may happen, and what it may swap in: both come from the
   * banner itself, so the alphabet stays in step if the logo is ever redrawn. */
  var positions = [];
  var alphabet = [];
  for (var i = 0; i < current.length; i++) {
    var glyph = current[i];
    if (glyph === " " || glyph === "\n") {
      continue;
    }
    positions.push(i);
    if (alphabet.indexOf(glyph) === -1) {
      alphabet.push(glyph);
    }
  }

  if (positions.length <= MAX_DAMAGE || alphabet.length < 2) {
    return;
  }

  var queue = [];
  var damaged = Object.create(null);
  /* The character repaired most recently, kept out of the next draw: picking
   * it straight back up would mean it is never seen intact. */
  var lastRepaired = -1;

  function pick(list) {
    return list[Math.floor(Math.random() * list.length)];
  }

  function render() {
    pre.textContent = current.join("");
  }

  function damage() {
    var index;
    do {
      index = pick(positions);
    } while (index in damaged || index === lastRepaired);

    var replacement;
    do {
      replacement = pick(alphabet);
    } while (replacement === original[index]);

    damaged[index] = true;
    queue.push(index);
    current[index] = replacement;
  }

  function repairOldest() {
    var index = queue.shift();
    delete damaged[index];
    current[index] = original[index];
    lastRepaired = index;
  }

  /* setTimeout rather than setInterval: the delay is redrawn every time. */
  function every(action) {
    window.setTimeout(function () {
      action();
      every(action);
    }, MIN_DELAY + Math.random() * (MAX_DELAY - MIN_DELAY));
  }

  while (queue.length < MIN_DAMAGE) {
    damage();
  }
  render();

  every(function () {
    if (queue.length < MAX_DAMAGE) {
      damage();
      render();
    }
  });

  every(function () {
    if (queue.length > MIN_DAMAGE) {
      repairOldest();
      render();
    }
  });
})();
