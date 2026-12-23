def tblx2() -> list:
    return [[f"{(512 + row * 16 + col):03X}" for col in range(16)] for row in range(16)]
