def xor_crypt(data: bytes, key: str) -> bytes:
    """XOR шифрование/дешифрование с повторяющимся ключом."""
    key_bytes = key.encode('utf-8')
    return bytes([data[i] ^ key_bytes[i % len(key_bytes)] for i in range(len(data))])

def pack_to_7bit(data: bytes) -> list:
    """Упаковка потока 8-битных байт в массив 7-битных значений."""
    packed = []
    current_bits = 0
    bits_count = 0
    
    for byte in data:
        current_bits = (current_bits << 8) | byte
        bits_count += 8
        while bits_count >= 7:
            bits_count -= 7
            val = (current_bits >> bits_count) & 0x7F
            packed.append(val)
        current_bits &= (1 << bits_count) - 1
        
    if bits_count > 0:
        val = (current_bits << (7 - bits_count)) & 0x7F
        packed.append(val)
        
    return packed

def unpack_from_7bit(packed: list, original_len: int) -> bytes:
    """Распаковка массива 7-битных значений обратно в 8-битные байты."""
    data = bytearray()
    current_bits = 0
    bits_count = 0
    
    for val in packed:
        current_bits = (current_bits << 7) | (val & 0x7F)
        bits_count += 7
        while bits_count >= 8:
            bits_count -= 8
            byte = (current_bits >> bits_count) & 0xFF
            data.append(byte)
        current_bits &= (1 << bits_count) - 1
        
    return bytes(data[:original_len])