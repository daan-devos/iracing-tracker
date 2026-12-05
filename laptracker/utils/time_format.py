"""Omzetten van laptijden tussen tekst ("2:17.452") en milliseconden."""


def parse_lap_time(text):
    """Zet een laptijd zoals '2:17.452', '1:47.3' of '59.812' om naar ms.

    Geeft een ValueError bij een ongeldige invoer.
    """
    text = text.strip().replace(",", ".")
    if not text:
        raise ValueError("Laptijd mag niet leeg zijn.")

    try:
        if ":" in text:
            minutes_part, seconds_part = text.split(":")
            minutes = int(minutes_part)
        else:
            minutes, seconds_part = 0, text
        seconds = float(seconds_part)
    except ValueError:
        raise ValueError(
            f"Ongeldige laptijd '{text}'. Gebruik het formaat m:ss.mmm, "
            "bijvoorbeeld 2:17.452"
        )

    if minutes < 0 or seconds < 0 or (":" in text and seconds >= 60):
        raise ValueError(f"Ongeldige laptijd '{text}'.")

    total_ms = round((minutes * 60 + seconds) * 1000)
    if total_ms <= 0:
        raise ValueError("Laptijd moet groter zijn dan 0.")
    return total_ms


def format_lap_time(ms):
    """Zet milliseconden om naar tekst, bv. 137452 -> '2:17.452'."""
    minutes, rest = divmod(int(ms), 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{minutes}:{seconds:02d}.{millis:03d}"
