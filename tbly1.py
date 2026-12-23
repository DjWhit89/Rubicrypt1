def tbly1() -> list:
    start_val, span = 1024, 254
    return [[f"{(start_val + ((row * 16 + col) % span)):03X}" for col in range(16)] for row in range(16)]
