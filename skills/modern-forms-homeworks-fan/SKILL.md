---
name: modern-forms-homeworks-fan
description: Set up Modern Forms Wi-Fi ceiling fans on a Lutron HomeWorks QSX system with Designer's Ethernet Device commands (no gateway), and program keypad buttons for fan speed and fan light. Use when someone wants to control a Modern Forms smart fan from HomeWorks keypads, add another fan to a project that already has one, put a fan or its light in a scene (Room, Good Night, All Off), run two fans from one button, or fix a fan button that does nothing, breaks its cycle or shows no LED.
---

# Modern Forms fans on Lutron HomeWorks QSX

A Modern Forms fan takes commands as small web requests on its own Wi-Fi address (HTTP POST to `/mf`,
port 80). A HomeWorks QSX processor can send raw bytes to a network device, so each fan command is
stored in Lutron Designer as one complete web request in hex. Keypad buttons then send those commands.

You do the parts a computer can do (plan, test the fans over the network, write the command set files,
check the work) and walk the person through the Designer steps, one screen at a time. If you can see
and control their screen, do the Designer steps yourself and read each result back before moving on.

**Say these limits before starting, in plain words:**

- One-way. The processor sends and never listens, so keypads do not follow changes made from the
  Modern Forms app or remote.
- Not supported by Lutron or Modern Forms. A fan firmware update could break it. Modern Forms'
  supported Lutron route is its gateway.
- HomeWorks QSX only. Not checked on RadioRA 3.
- Local network only, and at most **five** Ethernet devices on a processor's Ethernet link.

Never Save or Transfer for the person unless they ask. Tell them when the project is ready for it.

## 1. Collect

Ask for what is missing; do not guess addresses.

| Need | Notes |
|---|---|
| Each fan: room, name, fixed IP address | Fixed means a DHCP reservation or static address. The address is baked into every command. |
| Which fans always run together | They share one pair of buttons and one pair of variables (section 6). |
| Which keypad buttons do what | Usually FAN SPEED and FAN LIGHT per room; note any scene buttons that should include the fan. |
| Speeds wanted | Default: Off, Low, Medium, High using fan speeds 2, 4, 6. |
| Light cycle | Default: Off, 100, 75, 50, 25, Off (starts bright, dims). Ask if they prefer starting dim. |
| Designer version | Built on 26.8. |

Count the fans. More than five on one processor does not fit.

## 2. Test each fan from the network

Run from a computer on the same network (the script is in this skill's `scripts` folder):

```
python scripts/make_commands.py --ip 192.168.1.12 --status
python scripts/make_commands.py --ip 192.168.1.12 --send "Light 50%"
```

`--status` changes nothing and returns the fan's state as JSON. No reply means a network problem;
fix that first (wrong address, different VLAN, Wi-Fi client isolation). Only send a command with the
person's agreement: it moves a real fan.

## 3. Write one command set per fan

```
python scripts/make_commands.py --ip 192.168.1.12 --name "Modern Forms Fan Living Room" "Living Room.csv"
```

Every fan needs its own file and its own set name, because its address is inside every command.
Each file holds 17 commands: Fan On, Fan Off, Fan Speed 1 to 6, Fan Forward, Fan Reverse, Light On,
Light Off, Light 25% / 50% / 75% / 100%, All Off (fan and light off in one request).

## 4. Designer: command sets, devices, link

1. **Tools > Configure Integration > Ethernet Device Commands > Import.** Pick each CSV. Import always
   adds a new set. Check: Data Type Hex, 17 commands, direction To Ethernet device, RS232 terminator
   unticked.
2. **Design > equipment**, select the fan's room. Toolbox **Devices** tab > **Ethernet Device** (add it
   with Edit Toolbox, search "Ethernet", if the tile is missing). Add one per fan and name it.
3. **Show Device Details** on each device: Address = the fan's IP, Port Number = **80** (not the
   default), then the command set. Set the command set **last** and read the row back; the choice can
   be lost if you edit the other cells after it.
4. **Design > link assignment > Ethernet** (under the processor): tick each fan. The counter shows
   n of 5.

## 5. Designer: variables

**Program > variables > Add variable**, one pair per fan (or per group of fans that run together):

| Variable | States, in order |
|---|---|
| `<Room> Fan Speed` | Off, Low, Medium, High |
| `<Room> Fan Light` | Off, 25, 50, 75, 100 |

The first state is the default after a transfer, so it must be Off.

## 6. Designer: buttons

### Cycling button (one press per step)

Select the button, then **Program Type > SingleVariable >** the variable. Designer warns that existing
programming is removed. The button now has one tab per state. On **every** tab:

1. **Button Type: Single Action.** Toggle breaks the cycle, and some keypads default to Toggle.
2. Show All **Ethernet Devices**: tick the fan, choose the command for the *next* step.
3. Show All **Variables**: tick the variable, set it to the *next* state.
4. On every tab except Off: **LED Logic > Reverse Logic** (reads "Scene (Reverse Logic)"). LED logic
   only follows lighting zones, so this is what makes the LED show "fan is on".

| Speed tab | Command | Variable becomes |
|---|---|---|
| Off | Fan Speed 2 | Low |
| Low | Fan Speed 4 | Medium |
| Medium | Fan Speed 6 | High |
| High | Fan Off | Off |

| Light tab | Command | Variable becomes |
|---|---|---|
| Off | Light 100% | 100 |
| 100 | Light 75% | 75 |
| 75 | Light 50% | 50 |
| 50 | Light 25% | 25 |
| 25 | Light Off | Off |

The tabs appear in the variable's state order (Off, 25, 50, 75, 100), not in cycle order. Fill each
tab by its name.

### Fan in a scene button

On the scene's **Press On**, add the fan with one command (for example Light 50%) and the matching
variable state (50), so the cycling button continues from there.

**Always open the Off Level tab of a Toggle button afterwards.** Designer adds the fan there too, with
the set's first command, **Fan On**. Left alone, turning the room off starts the fan. Change it to the
off command and set the variable to Off. This happens on each button separately, even when buttons
use one shared scene.

### Fan and light off together

One press can send a fan only **one** command. Use **All Off**, and set both of the fan's variables to
Off. For any other combination (speed and light together), add a command to the set whose request
carries both settings: Configure Integration > Add command, paste the name and the hex.

The example project shows this on a real button: Living Room Entry, right-hand keypad, **GLOBAL OFF**.
It is a Toggle button on a shared scene, and both Press On and Off Level send All Off and set Fan Light
and Fan Speed to Off. Open it when the person wants to see a finished scene button.

### Two fans on one button

Each fan keeps its own command set and device. Make **one** pair of variables for the group. On every
tab tick both fans with the same command, then set the group's variable.

## 7. Check before handing back

Read every tab of every button you touched and confirm:

- Single Action on every state tab of a cycling button.
- Each tab's command and next state match the tables above; the last step returns to Off.
- Reverse Logic on every tab except Off.
- No Toggle button has "Fan On" on its Off Level tab.
- Every fan is on the Ethernet link, with port 80 and its own command set.

Then the person saves and transfers. After the transfer, have them press each button through a full
cycle, and each scene on and off, watching the fan. Report what you checked on screen and what only a
live press can prove; do not call an untested button working.

## If something is wrong

| Symptom | Cause |
|---|---|
| Nothing happens | Wrong address or port (must be 80), fan not on the Ethernet link, processor cannot reach the fan's network, or the project was not transferred. Repeat `--status`. |
| Wrong fan moves | The device points at another fan's command set. |
| Button alternates between two things | A state tab is still Toggle. |
| LED never lights | Reverse Logic missing on the on-state tabs. |
| Fan starts when the room is turned off | "Fan On" on a Toggle button's Off Level tab. |
| Keypad and fan out of step | Someone used the app or remote. Cycle through to Off to realign. It also starts at Off after every transfer. |
| The fan's address changed | Write a new command set for the new address, import it, point the device at it and change its address. |

The full illustrated guide, a ready-made command set and an example Designer project are in the
repository this skill comes from: `docs/Integration Guide.pdf`, `example/`. The example has the cycling
FAN LIGHT and FAN SPEED buttons and the GLOBAL OFF scene button described above.
