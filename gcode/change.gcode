; Plate change in small steps: the bed's part of it. The queue sends one step only after the one before has been proven (control/x1cqueue/change.py); the
; ladder's steps in between go to the board. Order: clear, (hook), hang, (grip), peel, (out), show, low, (feed), lay, (park), up.
; Between two steps the printer has nothing left to do: if computer, network or board fail, everything stands still after the step that was ordered last.
; After every step the queue adds "M400" and a marker that appears in the printer's status when the last move is really over.
; ZCLEAR, ZHANG, ZLOW, ZLAY, ZHOLD: heights from config.json (docs/DESIGN.md). Only Z moves, and never without the printer having said that Z is homed.
; F600 = 10 mm/s is the speed at which Bambu's own end code moves the bed.

;== clear: strip above the ladder's teeth. Bambu's end code has left the motors at half their current
M17 X1.2 Y1.2 Z0.75
G90
G1 ZCLEAR F600

;== hang: the strip comes to rest on the pawls, the bed goes 12 mm deeper. Most of the plate still sticks to it
G90
G1 ZHANG F300

;== peel: the ladder holds the strip. The bed goes on down and leaves the plate
G90
G1 ZLOW F300

;== show: the ladder is outside with the finished plate. The bed stands where the camera sees it, and no higher than "clear": a loose part,
; as high as a print may be, could still stand on it, and nobody has looked yet
G90
G1 ZCLEAR F600

;== low: under the blanks
G90
G1 ZLOW F600

;== lay: up to 1 mm below the blank in front
G90
G1 ZLAY F300

;== up: the ladder is out of the way. The bed takes the blank along, past the pawls
M17 X1.2 Y1.2 Z0.75
G90
G1 ZHOLD F300
