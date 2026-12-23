def tblx() -> list:
    return [[f"{(row * 16 + col):02X}" for col in range(16)] for row in range(16)]
