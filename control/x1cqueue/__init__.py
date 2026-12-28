"""Print queue for the plate changer "x1c-lite" (Bambu Lab X1 Carbon)."""
class Halt(Exception):
    """The queue stops here and starts nothing more until a person says so."""
class Away(Halt):
    """Printer or board cannot be reached. While nothing is moving, the queue may simply ask again later."""
