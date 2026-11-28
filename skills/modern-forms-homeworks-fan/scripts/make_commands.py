"""Modern Forms fan commands as a Lutron Designer Ethernet-device command set (CSV, Hex).

Write a command set file for one fan (each fan needs its own: its address is inside every command):
    python make_commands.py --ip 192.168.1.12 --name "Modern Forms Fan" "Modern Forms Fan.csv"
Send one command straight to a fan from this computer, to test before programming:
    python make_commands.py --ip 192.168.1.12 --send "Light 50%"
Ask the fan for its status (read-only):
    python make_commands.py --ip 192.168.1.12 --status
"""
import argparse
import json
import socket

CMDS = [("Fan On", {"fanOn": True}), ("Fan Off", {"fanOn": False})]
CMDS += [(f"Fan Speed {n}", {"fanOn": True, "fanSpeed": n}) for n in range(1, 7)]
CMDS += [("Fan Forward", {"fanDirection": "forward"}), ("Fan Reverse", {"fanDirection": "reverse"}),
         ("Light On", {"lightOn": True}), ("Light Off", {"lightOn": False})]
CMDS += [(f"Light {p}%", {"lightOn": True, "lightBrightness": p}) for p in (25, 50, 75, 100)]
CMDS += [("All Off", {"fanOn": False, "lightOn": False})]
DIRECTION = "Command Direction (To 3rd Party = To, From 3rd Party = From, To & From 3rd Party = Both)"
MAX_HEX_CHARS = 4000  # Designer's limit for one command


def request(ip, body):
    """One complete HTTP request: the bytes Designer stores as a command."""
    b = json.dumps(body, separators=(",", ":")).encode()
    head = (f"POST /mf HTTP/1.1\r\nHost: {ip}\r\nContent-Type: application/json\r\n"
            f"Content-Length: {len(b)}\r\nConnection: close\r\n\r\n").encode()
    return head + b


def command_set_csv(ip, name):
    lines = ["Command Set,Data Format (ASCII or Hex),Terminator String", f"{name},Hex,",
             "---End of Integration Command Set---", f'Command Set,Command Name,"{DIRECTION}",Command Data']
    for cmd, body in CMDS:
        hx = " ".join(f"{x:02X}" for x in request(ip, body))
        if len(hx) > MAX_HEX_CHARS:
            raise ValueError(f"{cmd}: {len(hx)} characters, Designer takes {MAX_HEX_CHARS}")
        lines.append(f"{name},{cmd},To,{hx}")
    lines.append("---End of Integration Command---")
    return "\r\n".join(lines) + "\r\n"


def send(ip, body, timeout=8):
    with socket.create_connection((ip, 80), timeout=timeout) as s:
        s.sendall(request(ip, body))
        s.settimeout(timeout)
        data = b""
        try:
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                data += chunk
        except socket.timeout:
            pass
    return data.decode(errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", nargs="?", help="CSV file to write")
    ap.add_argument("--ip", default="192.168.1.12", help="the fan's fixed IPv4 address")
    ap.add_argument("--name", default="Modern Forms Fan", help="command set name shown in Designer")
    ap.add_argument("--send", metavar="COMMAND", help='send one command to the fan, e.g. "Fan Speed 3"')
    ap.add_argument("--status", action="store_true", help="query the fan's state (changes nothing)")
    a = ap.parse_args()
    try:
        socket.inet_aton(a.ip)
    except OSError:
        ap.error(f"not an IPv4 address: {a.ip}")
    if a.status:
        print(send(a.ip, {"queryDynamicShadowData": 1})[:1500])
    elif a.send:
        names = dict(CMDS)
        if a.send not in names:
            ap.error("unknown command; choose one of: " + ", ".join(names))
        print(send(a.ip, names[a.send])[:600])
    elif a.out:
        if "," in a.name or '"' in a.name:
            ap.error("the set name cannot contain a comma or a quote")
        with open(a.out, "w", newline="", encoding="ascii") as f:
            f.write(command_set_csv(a.ip, a.name))
        print(f"{len(CMDS)} commands for {a.ip} written to {a.out}")
    else:
        ap.error("give a CSV file to write, or --send / --status")


if __name__ == "__main__":
    main()
