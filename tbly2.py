def tbly2() -> list:
    start_val, span = 1278, 257
    return [[f"{(start_val + ((row * 16 + col) % span)):03X}" for col in range(16)] for row in range(16)]
