# Installation from a web page

**Status: tried successfully, not offered yet.** January 2027. There is nothing
to download so far, so there is no public page either. What was tested and what
was not is listed [below](#tested).

A web page can install libretouch on a speaker with the stock firmware. The user
enters the address of the speaker and presses a button. There is no USB drive, no
program to install, and no key to hold.

## Compared with the other ways

| | USB drive and keys | Web page | `tools/upload_stu.py` |
|---|---|---|---|
| Needs | a USB drive | the speaker on the network | the same, and a computer with Python |
| Previous system stays as a fallback | no | yes | yes |
| Works from libretouch | yes | no | no |
| Works when the system does not start | yes | no | no |
| Package comes from | the drive | a web server | the computer |

## How it works

It uses the same interface as `upload_stu.py`. The page only makes the request;
the speaker downloads and installs by itself.

1. The browser sends `swUpdateStart` with the address of an update list to port
   8090 of the speaker.
2. The speaker fetches the list, and looks for its own model in it.
3. It downloads the package named there, writes it to the slot that is not in use,
   and restarts into it.
4. libretouch confirms itself after about 160 seconds. Until then, a reset leads
   back to the stock firmware.

### The request

The speaker wants this as the body of a `POST` to
`http://ADDRESS:8090/swUpdateStart`:

```xml
<swUpdateStart indexUrl="http://SERVER/index.xml" force="true" />
```

A script on the page cannot send it. `fetch` to an unencrypted address is blocked
on an HTTPS page, and an XML request to another origin needs a permission that the
speaker does not give. An ordinary form may be sent there, however. With
`enctype="text/plain"` the browser writes `name=value` without changing any
characters, so the request is split at its first `=`:

```html
<form id="f" method="post" enctype="text/plain" target="_blank">
  <input type="hidden" id="i">
</form>
<script>
function install(address, list) {
  const xml = `<swUpdateStart indexUrl="${list}" force="true" />`;
  const at = xml.indexOf("=");
  const input = document.getElementById("i");
  input.name = xml.slice(0, at);
  input.value = xml.slice(at + 1);
  const form = document.getElementById("f");
  form.action = `http://${address}:8090/swUpdateStart`;
  form.submit();
}
</script>
```

The browser adds a line end, which the speaker accepts, as it does the content type
`text/plain`. Check the address before using it, for example against
`/^[\w.-]+$/`.

### The list

`build_index()` in `tools/upload_stu.py` writes it. Each model has an entry:

```xml
<INDEX REVISION="02.11.00">
  <DEVICE ID="0x0923" PRODUCTNAME="SoundTouch 20">
    <HARDWARE REVISION="00.01.00">
      <RELEASE REVISION="28.0.0.0.0" HTTPHOST="http://SERVER" URLPATH="path">
        <IMAGE SUBID="0" LENGTH="62891368" CRC="0x…" FILENAME="libretouch.stu" />
      </RELEASE>
    </HARDWARE>
  </DEVICE>
</INDEX>
```

The package is fetched from `HTTPHOST/URLPATH/FILENAME`. `LENGTH` and `CRC` (CRC32)
are those of the whole file. A published list should name only supported models: the
package contains more targets than that.

### The answers

The browser shows them as they are, in the new tab.

| Answer | Meaning |
|---|---|
| `<status>/swUpdateStart</status>` | accepted, the download begins |
| `SW_UPDATE_CHECK_UNSUPPORTED_DEVICE` (4002) | the model is not in the list |
| `SW_UPDATE_CHECK_HTTP_ERROR` (4004) | the list could not be fetched, for example because of its certificate |

## What a public page has to deal with

- **The page does not learn anything.** The browser does not let it read the
  answer or the progress (`/swUpdateQuery`). It has to explain what the user will
  see: the browser's question about an unencrypted connection, the bare answer, and
  then the speaker.
- **Finding the address.** The page cannot look for speakers. The user needs the
  address from the router.
- **Version of the stock firmware.** It has to be 15.00.20 or newer, which the page
  cannot check.
- **A speaker that stops answering.** After requests with a list on a server that
  the speaker could not reach, its update service did not answer correct requests
  either, until it was restarted. That was seen once; the cause is likely but not
  proven. The page should suggest a restart.
- **Privacy.** The speaker adds its serial number to the address of the list. The
  operator of that server sees it, together with the IP address, and the privacy
  notice has to say so.
- **Responsibility.** The request needs no password. The page must not start
  anything by itself, and has to say what it replaces before the button.

libretouch itself does not accept requests of this kind: its interface needs a
browser that was allowed on the speaker, and a header that a form cannot send.

## Hosting

- The page and the list on libretouch.net, which is served by GitHub Pages.
- The package as a file of a GitHub release. `HTTPHOST` is then
  `https://github.com`, and `URLPATH` is
  `libretouch/libretouch/releases/download/VERSION`. GitHub redirects such
  downloads, which the speaker follows.

## Tested

On a SoundTouch 20 Series III (`spotty_sm2`) with stock firmware 27.0.6, from
Firefox 162 on Linux. The page was served over HTTPS in the local network, the list
and the package over HTTP.

| | Result |
|---|---|
| Request from the form | accepted, after a question of the browser |
| List without the model | refused with 4002, nothing installed |
| Package by way of a redirect (302) | downloaded |
| Complete installation | worked, 2 minutes 15 seconds from the button until libretouch answered |
| Afterwards | libretouch confirmed itself, the stock firmware is in the other slot, the bootloader is unchanged |
| List over HTTPS with a self-made certificate | refused with 4004 |
| HTTPS to libretouch.net and GitHub with `curl` on the speaker | certificates accepted |

## To be tested first

1. The list and the package over HTTPS with a public certificate, by the update
   service itself and not just with `curl`.
2. A page on the internet instead of one in the local network. Browsers
   increasingly restrict what public pages may reach on local networks.
3. Chrome, Edge and Safari, and phones.
4. A download that is interrupted.
