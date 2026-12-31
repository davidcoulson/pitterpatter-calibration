# PitterPatter: Calibration

Works out how far each Bluetooth proxy reads long or short, and corrects it, for
[PitterPatter](https://github.com/davidcoulson/pitterpatter), which shows where people,
pets and things are in the house, in Home Assistant.

The proxies calibrate each other: every proxy hears the others' beacons at a
distance known from the floor plan. Calibration collects those readings and
works out one correction per proxy.

![The Calibration page: a run's per-proxy factors with a before and after error and a warning not to apply a worse solve](https://raw.githubusercontent.com/davidcoulson/pitterpatter/main/img/screenshots/pitterpatter-calibration.png)

PitterPatter applies corrections that are stored, but only PitterPatter: Calibration
measures new ones. Its samples are also what the proxy self-test and
`sensor.pitterpatter_position_accuracy` work from, so those have no figures without
it, and the Advice page of
[PitterPatter: Lab](https://github.com/davidcoulson/pitterpatter-lab) judges rooms without
the measured errors. A house that calibrated before it was an add-on
gets a notice in Repairs saying so.

## What it needs

- PitterPatter 2026.12.25.3 or later, installed and set up. If it is missing or too
  old, PitterPatter: Calibration waits and Repairs says what to do.
- Home Assistant 2026.10.0 or later.
- At least three proxies on a floor, placed on PitterPatter's plan where they really
  are, and a scale set for the floor.
- Proxies that send an iBeacon and hear each other. Shelly proxies already do;
  an ESPHome proxy needs a few lines, shown under
  [What you need](https://github.com/davidcoulson/pitterpatter/blob/main/docs/install.md#what-you-need).
  A proxy that sends no beacon can still get a correction from what it hears of
  the others, but the self-test cannot locate it.
- [davidcoulson/bermuda](https://github.com/davidcoulson/bermuda) is
  recommended, though Bermuda as it comes works too. With the fork, samples
  come from its table of what each proxy hears of the others. Without it,
  Calibration asks Bermuda for a full dump of its devices each round, which is
  several megabytes on a large install and holds up Home Assistant while it is
  built, so those rounds come four times less often.

## Install

1. In the Home Assistant Marketplace, add
   `https://github.com/davidcoulson/pitterpatter-calibration` as a custom
   repository of the type Integration, and download it.
2. Restart Home Assistant.
3. Under Settings > Devices & services, add **PitterPatter: Calibration**. There is
   nothing to fill in.
4. Refresh the browser.

It adds the **Calibration** page to PitterPatter, under Settings → Expert tools and for
administrators, and `binary_sensor.pitterpatter_calibrating`. If PitterPatter made that
sensor before calibration was an add-on, it takes it over, with its history.

## Calibrate

Open **Calibration** in PitterPatter. For most homes, turn **Auto calibration** on
and leave it.

### Auto calibration

It samples every floor every 30 seconds (every 2 minutes without the Bermuda
fork), and works the corrections out again every 15 minutes. It keeps up to 720
readings for each pair of proxies (six hours' worth at 30 seconds, longer
without the fork) and forgets a pair not heard for six hours. The first try is
after 5 minutes at the earliest; a floor gets a result once enough proxies have
heard each other. After a Home Assistant restart it goes on by itself, with the
latest 100 readings of each pair.

Before it writes anything it judges each floor's new corrections with the
self-test: how far each proxy lands from where it is placed, located from what
the others hear. It compares three cases: no corrections, the corrections in
place, and the new ones.

- It uses the new set only when the median error gets at least 2 % better. If
  no correction moved by more than 1 %, it leaves things as they are.
- It takes its own earlier corrections out again if having none is better.
- Otherwise it leaves the floor alone.

What it decided, and the three figures, show beside each floor's result.

The self-test is taken on readings the new corrections were not worked out
from: the newest third of each pair's readings, at least five. The three readings
just before those are left out of both. A pair of proxies with fewer
than thirteen readings is used whole, for both. When the self-test can place
fewer than three of the floor's proxies it gives no verdict, and auto
calibration goes by the fit alone: it uses the new set unless the fit's own
error got worse.

Where a floor has location pins, the same three cases are also scored on them.
That figure is the median of the pins' own median errors. It uses distances
alone (no fingerprint) and only the pins that kept their raw readings and can be
placed in all three cases. It is only shown; nothing is decided on it. Proxies sit high and on
walls, phones and watches do not, and the two can rank a calibration
differently.

### A timed run

Pick the floor in the page's header, set **Duration (s)** (60 to 3600, 600 to
start with) and press **Start run**. It samples every 10 seconds (every 40
without the Bermuda fork), and works the corrections out when the time is up.
**Solve now** works them out from the readings collected so far, and **Cancel**
stops the run. A timed run replaces the readings collected
before it, and cannot start while auto calibration is on.

Nothing changes until you press **Apply corrections**. **When the run has
finished, press Solve now before you apply.** The result made when the time runs
out has not been through the self-test: it is marked *do not apply* only if the
fit's own error got worse. **Solve now** adds the self-test verdict described
above, shown as *self-test median* beside the floor's result (there is none when
the self-test cannot place three proxies, or with corrections written into
Bermuda). On a result marked *do not apply* the button reads **Apply anyway**
and asks you to confirm. A result can be
applied once, and only while the layout is as it was when it was worked out:
after an apply, a change to the layout or a restart, work it out again.

A run needs at least four usable links: one proxy heard by another five times
or more, the two at least 0.3 m apart. The result lists each proxy's factor, and marks as *low* confidence a
factor below 0.5 or above 2, or from fewer than three pairs. Proxies with no
samples, or that Bermuda's readings could not be matched to, are listed too. Factors stay between 0.2 and 5.

**Reset** removes the floor's corrections. A proxy left out of calibration
(below) keeps its own.

### When to calibrate again

Calibrate again after you change a floor's scale, whether by hand or from its
[alignment anchors](https://github.com/davidcoulson/pitterpatter/blob/main/docs/edit.md#lining-the-floors-up):
the corrections were learned against distances measured at the old scale.

### Leave one proxy out

To keep calibration away from one proxy, turn on *Leave this proxy's correction
alone* in its panel on PitterPatter's Edit page. The proxy is kept out of the fit,
and neither a run nor **Reset** touches a correction you set. (With PitterPatter
2026.12.29.5 or older, **Reset** removes it too: note it down first.)

This is for a proxy whose distances are wrong in a way one factor cannot fix.
A wall tablet acting as a proxy read 3.2 m for something 2.1 m away and 2.5 m
for something 8.5 m away: long up close, far too short across the room. Left in
the fit, a proxy like that drags every other proxy's correction with it.

The other switch there, *Use in positioning*, does the opposite: the proxy
still calibrates and self-tests, it just no longer steers the position.

### Where the corrections go

The corrections are stored with PitterPatter's layout and applied by PitterPatter, which
[fades a stretch out close to a proxy](https://github.com/davidcoulson/pitterpatter/blob/main/docs/positioning.md#close-range).

With PitterPatter's `calibration_target` set to `bermuda` (**Calibration writes to**
on the Tuning page), they are written into Bermuda as per-scanner RSSI offsets
instead, so Bermuda's own sensors are corrected too. This needs the Bermuda
fork. The self-test cannot judge those, so auto calibration applies them
without it.

## Leave auto calibration on for fused or fingerprint positioning

If PitterPatter's `position_estimator` is `fused` or `fingerprint`, leave **Auto
calibration** on. Those two compare a thing with what the proxies hear of each
other. Proxies set to follow `binary_sensor.pitterpatter_calibrating` forward each
other's beacons only while it is on, and it is on only while calibration samples.

## The sensor and the actions

`binary_sensor.pitterpatter_calibrating` is on while calibration samples, in a timed
run or in auto. A proxy that should hear the other proxies' beacons only then
(a busy Wi-Fi light, say) can follow it from ESPHome with `ble_advert_filter`'s
`ibeacon_rules_enabled`.

The actions are for administrators. They keep the names they had in PitterPatter, so
your automations go on working:

| Action | Fields | What it does |
|---|---|---|
| `pitterpatter.start_calibration` | `floor`, `duration` (seconds, 600 if left out) | sample one floor, then work its corrections out |
| `pitterpatter.cancel_calibration` | | stop a run, or turn auto calibration off |
| `pitterpatter.apply_corrections` | `floor` (the last run's if left out) | use the corrections last worked out |
| `pitterpatter.reset_corrections` | `floor` (the last run's if left out) | remove a floor's corrections |
| `pitterpatter.set_auto_calibration` | `enabled` | turn auto calibration on or off |

It also answers two websocket commands, for administrators:
`pitterpatter/calibration/status` and `pitterpatter/calibration/action`.

## While it is not loaded

There is no Calibration page, the actions are not found, the two websocket
commands answer with an error, and nothing new is measured. Corrections already
stored stay in use.

## Load an update without a restart

An update comes out after a PitterPatter release that changed PitterPatter: Calibration,
and has that release's version number.

After downloading an update, run this action (admins only), then refresh the
browser:

```yaml
action: pitterpatter.reload_code
data:
  integration: pitterpatter_calibration
```

A restart works too, and is needed when an update changes the config flow or
the requirements.

## Disabling and removing

**Disabling it stops all calibration**, and the sensor is unavailable, until you
enable it again or remove it. Corrections already stored stay in use.

To remove it:

1. Under Settings > Devices & services, delete the **PitterPatter: Calibration**
   entry. That hands the sensor's entry back to PitterPatter, with its history, name
   and area. It stays unavailable until you install the add-on again.
2. Only then remove the download in the Marketplace, and restart Home Assistant.

If the files are gone already, download it again and restart Home Assistant
before you delete the entry. Deleted without the files, the sensor loses the
name and area you gave it.

If it fails to start, or its files were deleted while its entry is still there,
PitterPatter says "PitterPatter: Calibration is not running" in Repairs. The repair clears
itself when it runs again.

## Problems and source

Report problems at [PitterPatter's issues](https://github.com/davidcoulson/pitterpatter/issues).
This repository is built from `addons/pitterpatter_calibration` in
[PitterPatter's](https://github.com/davidcoulson/pitterpatter), so send changes there.
