// Plate changer "x1c-lite": Arduino UNO with a "CNC shield V3", one A4988 in the place X, NEMA17 motor. Reads seven switches, moves one ladder, answers over
// its USB cable. Nothing has to be filled in here.
//
//   shield      pin   what                          shield   pin   what (a switch joins its pin and GND)
//   X.STEP      2     step                          X-/X+    9     in
//   X.DIR       5     high = out. If the ladder     Y-/Y+    10    park
//                     runs the wrong way: turn      Z-/Z+    11    out
//                     the motor's plug around       Abort    A0    left        Hold     A1    right
//   EN          8     low = motor has current       Resume   A2    exit        CoolEn   A3    full
//
// A line from the computer:  NUMBER ORDER*CHECK      NUMBER: 8 hex digits, never the same twice; the answer repeats it. ORDER: ? look, I go in, O go out, P park,
// H grip the finished plate, X stop. CHECK: CRC-16. The answer:  NUMBER BOOT ERROR UPTIME AGE GAPS GOAL JOB END WENT MOTOR REACH, then for each switch ON MS N LAST*CHECK
// BOOT: the first number after the board was started. JOB: number of the last order that moved the ladder, GOAL: where to (255: it stands), END: how it ended,
// WENT: steps. REACH: steps from where "park" let go to where "in" clicked, on a way in. A line that is damaged gets no answer.
#include <avr/wdt.h>
#include <util/atomic.h>
#include <util/crc16.h>
#include "logic.h"
const uint8_t SIGNAL[N_IN] = {9, 10, 11, A0, A1, A2, A3}, STEP = 2, DIR = 5, OFF = 8;
Changer ch; uint32_t seen = 0, boot = 0; bool started = false;
char in[24]; uint8_t nIn = 0; bool bad = false; char out[400]; uint16_t nOut = 0, sent = 0;

// ---- the pulses come from timer 1 alone, at an even pace whatever the program does. They end by themselves at "last", also if the program should hang
volatile uint32_t pulses = 0, last = 0;
void pulse() { if (pulses == last) return; digitalWrite(STEP, HIGH); pulses++; digitalWrite(STEP, LOW); }
ISR(TIMER1_COMPA_vect) { pulse(); }
void drive(uint16_t rate) {
  static uint16_t now = 0;
  digitalWrite(OFF, !ch.motor()); if (rate == now) return;
  if (!rate) TIMSK1 = 0;
  else {
    uint16_t top = 2000000UL / rate - 1;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
      TCCR1B = _BV(WGM12);      // the counter stands still while the pace changes: so no pulse is lost and none comes twice
      if (!now) { digitalWrite(DIR, ch.goal != S_IN); last = ch.start + ch.limit; TCNT1 = 0; TIFR1 = _BV(OCF1A); TIMSK1 = _BV(OCIE1A); }
      OCR1A = top; if (TIFR1 & _BV(OCF1A)) TCNT1 = 0;                                 // a pulse is due this very moment and comes right after this block: from it the new pace counts
      else if (TCNT1 >= top) { TCNT1 = 0; TIFR1 = _BV(OCF1A); pulse(); }              // faster now, and the next pulse is overdue already
      TCCR1B = _BV(WGM12) | _BV(CS11);
    }
  }
  now = rate;
}
void look() {
  uint32_t t = millis(), p; if (t == seen && ch.ready) return;
  seen = t; bool l[N_IN]; for (uint8_t i = 0; i < N_IN; i++) l[i] = !digitalRead(SIGNAL[i]);
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) p = pulses;
  drive(ch.step(t, p, l));
}
uint16_t crc(const char *s, uint16_t n) { uint16_t c = 0; while (n--) c = _crc_xmodem_update(c, *s++); return c; }
void hex(uint32_t v, int8_t digits) { while (digits--) out[nOut++] = "0123456789abcdef"[v >> (4 * digits) & 15]; }
void put(uint32_t v) { out[nOut++] = ' '; ultoa(v, out + nOut, 10); nOut += strlen(out + nOut); }
void finish() { uint16_t c = crc(out, nOut); out[nOut++] = '*'; hex(c, 4); out[nOut++] = '\n'; sent = 0; }

void answer() {      // NNNNNNNN C*KKKK
  char *e; if (nIn != 15 || in[8] != ' ' || in[10] != '*' || !strchr("?IOPHX", in[9]) || strtoul(in + 11, &e, 16) != crc(in, 10) || *e) return;
  in[8] = 0; uint32_t n = strtoul(in, &e, 16); if (*e || !n) return;
  if (!started) { boot = n; started = true; look(); }      // from the first line on the switches are read
  uint8_t error = ch.order(in[9], n);
  nOut = 0; hex(n, 8); out[nOut++] = ' '; hex(boot, 8); put(error); put(ch.t); put(millis() - seen); put(ch.gaps); put(ch.goal); out[nOut++] = ' '; hex(ch.job, 8); put(ch.end); put(ch.went); put(ch.motor()); put(ch.reach);
  for (Input &i : ch.in) { put(i.v); put(ch.t - i.since); put(i.n); put(i.last); }
  finish();
}
void talk() {
  while (sent < nOut && Serial.availableForWrite()) Serial.write(out[sent++]);      // never waits: the switches come first
  if (sent < nOut) return;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') { in[nIn] = 0; bool good = !bad; if (good) answer(); nIn = 0; bad = false; if (good) return; }
    else if (nIn < sizeof in - 1) in[nIn++] = c; else bad = true;
  }
}
void setup() {
  wdt_disable(); digitalWrite(OFF, HIGH); pinMode(OFF, OUTPUT); pinMode(STEP, OUTPUT); pinMode(DIR, OUTPUT);
  for (uint8_t i = 0; i < N_IN; i++) pinMode(SIGNAL[i], INPUT_PULLUP);
  TCCR1A = 0;      // timer 1 counts halves of a microsecond up to OCR1A (drive)
  Serial.begin(38400); wdt_enable(WDTO_2S);
  strcpy(out, "x1c changer 2"); nOut = strlen(out); finish();      // says that it has started
}
void loop() { wdt_reset(); if (started) look(); talk(); }
