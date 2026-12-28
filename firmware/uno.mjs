// An UNO made of software, for control/tests/test_uno.py: runs the compiled program changer.ino.hex instruction by instruction (avr8js), with seven switches
// and a motor driver at its pins.   node uno.mjs FILE.hex FOLDER_WITH_node_modules
// Each line on stdin: {"ms": how long, "press": [7 x true/false], "send": "text to its serial port", "hang": true = the program stands still from now on}.
// Each line on stdout, what happened in that time: {"t": ms since start, "got": "text", "steps": pulses, "out": is DIR high, "motor": has the driver current,
// "fast": shortest time between two pulses in microseconds, "slow": longest, "starts": how often the watchdog has restarted it}
import fs from 'node:fs'; import path from 'node:path'; import readline from 'node:readline'; import { createRequire } from 'node:module';
const A = createRequire(path.resolve(process.argv[3], 'x.js'))('avr8js');
const flash = new Uint8Array(0x8000).fill(255);
for (const l of fs.readFileSync(process.argv[2], 'utf8').split(/\r?\n/)) if (l.startsWith(':') && l.slice(7, 9) === '00') { const n = parseInt(l.slice(1, 3), 16), a = parseInt(l.slice(3, 7), 16); for (let i = 0; i < n; i++) flash[a + i] = parseInt(l.slice(9 + 2 * i, 11 + 2 * i), 16); }
const HZ = 16e6, MS = HZ / 1000, cpu = new A.CPU(new Uint16Array(flash.buffer)), B = new A.AVRIOPort(cpu, A.portBConfig), C = new A.AVRIOPort(cpu, A.portCConfig), D = new A.AVRIOPort(cpu, A.portDConfig);
for (const t of [A.timer0Config, A.timer1Config, A.timer2Config]) new A.AVRTimer(cpu, t);
const uart = new A.AVRUSART(cpu, A.usart0Config, HZ), clock = new A.AVRClock(cpu, HZ, A.clockConfig); new A.AVRWatchdog(cpu, A.watchdogConfig, clock);
let got = '', rx = [], steps = 0, last = 0, fast = 1e9, slow = 0, high = false, starts = 0, hang = false;
uart.onByteTransmit = v => { got += String.fromCharCode(v); };
const reset = cpu.reset.bind(cpu); cpu.reset = () => { starts++; hang = false; reset(); };
const PINS = [[B, 1], [B, 2], [B, 3], [C, 0], [C, 1], [C, 2], [C, 3]];      // a pressed switch joins its pin to ground; an open one is held up inside the UNO
const levels = p => PINS.forEach(([q, i], k) => q.setPin(i, !p[k]));
D.addListener(() => { const h = D.pinState(2) === A.PinState.High; if (h && !high) { const d = (cpu.cycles - last) / 16; if (d < 50000) { fast = Math.min(fast, d); slow = Math.max(slow, d); } last = cpu.cycles; steps++; } high = h; });
levels([]); let end = 0;
for await (const l of readline.createInterface({ input: process.stdin })) {
  const q = JSON.parse(l); end += q.ms * MS; if (q.press) levels(q.press); if (q.hang) hang = true;
  for (const c of q.send || '') rx.push(c.charCodeAt(0));
  while (cpu.cycles < end) {
    for (let i = 0; i < 200; i++) { if (hang) cpu.cycles++; else A.avrInstruction(cpu); cpu.tick(); }
    if (rx.length && uart.writeByte(rx[0])) rx.shift();
  }
  process.stdout.write(JSON.stringify({ t: Math.round(cpu.cycles / MS * 1000) / 1000, got, steps, out: D.pinState(5) === A.PinState.High, motor: B.pinState(0) === A.PinState.Low, fast, slow, starts }) + '\n'); got = ''; steps = 0; fast = 1e9; slow = 0;
}
