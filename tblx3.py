def tblx3() -> list:
    return [[f"{(768 + row * 16 + col):03X}" for col in range(16)] for row in range(16)]
