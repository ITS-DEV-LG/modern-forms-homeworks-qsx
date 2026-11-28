# Modern Forms fans on Lutron HomeWorks QSX

Control Modern Forms Wi-Fi ceiling fans from Lutron HomeWorks QSX keypads without a gateway, using
Lutron Designer's Ethernet Device commands. Keypad buttons cycle fan speed and fan light level, and
scenes can include the fan.

Built and tested by Innovative Technology Solutions on a live HomeWorks QSX system with five fans,
Lutron Designer 26.8.

> **Not a supported integration.** Neither Lutron nor Modern Forms documents this route, and a fan
> firmware update could change it. Modern Forms' supported route for Lutron is its gateway. Test on
> your own system before relying on it. This project is not affiliated with or endorsed by Lutron or
> Modern Forms; their names are used only to say what this works with.

## How it works

A Modern Forms fan accepts commands as small web requests on its own address (HTTP POST to `/mf`,
port 80). A HomeWorks QSX processor can send raw bytes to a network device. Each fan command is stored
in Designer as one complete web request in hex, and a keypad button sends it.

## What is here

| File | Use |
|---|---|
| [`docs/Integration Guide.pdf`](docs/Integration%20Guide.pdf) | Step-by-step guide with screenshots |
| `docs/Integration Guide.html` | Same guide, with a command-set generator that runs in the browser |
| [`Modern Forms Fan - command set.csv`](Modern%20Forms%20Fan%20-%20command%20set.csv) | Ready-to-import command set for a fan at 192.168.1.12 |
| [`make_commands.py`](make_commands.py) | Writes the command set for any address, and tests a fan from your computer |
| `example/Modern Forms Fan Example.hw` | Example Designer project (26.8 or later, Places > Browse local) |
| [`skills/modern-forms-homeworks-fan`](skills/modern-forms-homeworks-fan/SKILL.md) | A Claude skill that plans and walks through the whole setup |

## Quick start

1. Give the fan a fixed IP address and confirm it answers:
   ```
   python make_commands.py --ip 192.168.1.12 --status
   ```
2. Write its command set (each fan needs its own, because its address is inside every command):
   ```
   python make_commands.py --ip 192.168.1.12 --name "Modern Forms Fan" "Modern Forms Fan.csv"
   ```
3. In Designer: **Tools > Configure Integration > Import** the file, add an **Ethernet Device** in the
   fan's room (address, port **80**, the command set), and tick it on the processor's **Ethernet** link.
4. Program the buttons. The [guide](docs/Integration%20Guide.pdf) covers single commands, cycling
   buttons with variables, the keypad LED, scenes, turning fan and light off together, and two fans on
   one button.

Python 3.8 or later, no packages to install. No Python? Open `docs/Integration Guide.html` and use the
generator in step 2.

## Limits

- **One-way.** The processor sends and does not listen. Keypads do not follow changes made from the
  Modern Forms app or remote.
- **HomeWorks QSX only.** Not checked on RadioRA 3.
- **Five fans per processor.** The processor's Ethernet link holds five devices.
- **Local network only.** The processor must reach the fan's address, and the address must not change.
- **The example project** was made before the *All Off* command existed and has 16 commands; import
  the CSV to get all 17. It has been restored and read back in SQL Server after its final clean-up but
  not re-opened in Designer since; tell us if it does not open.

## Using the Claude skill

Copy the `skills/modern-forms-homeworks-fan` folder into your Claude skills folder (for Claude Code:
`~/.claude/skills/`), then ask Claude to set up a Modern Forms fan on HomeWorks. It collects the fan
addresses and button plan, tests the fans, writes the command sets and walks you through Designer.

## Licence

[MIT](LICENSE). Provided as is, with no warranty.
