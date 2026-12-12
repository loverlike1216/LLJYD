"""Export a bounded little-endian RV32 ELF load image and its metadata."""

import argparse
import json
import struct
from pathlib import Path

ELF_HEADER = struct.Struct("<16sHHIIIIIHHHHHH")
PROGRAM_HEADER = struct.Struct("<IIIIIIII")
MAX_IMAGE_BYTES = 16 * 1024 * 1024


def load_elf(elf_path):
    data = elf_path.read_bytes()
    if len(data) < ELF_HEADER.size:
        raise ValueError("truncated ELF header")
    header = ELF_HEADER.unpack_from(data)
    ident, elf_type, machine, version, entry, offset = header[:6]
    if ident[:7] != b"\x7fELF\x01\x01\x01" or (elf_type, machine, version) != (2, 243, 1):
        raise ValueError("expected a little-endian RISC-V ELF32 executable")
    record_size, count = header[9:11]
    if record_size != PROGRAM_HEADER.size or offset + count * record_size > len(data):
        raise ValueError("invalid ELF program header table")

    segments = []
    entry_address = None
    for i in range(count):
        kind, start, virtual, physical, filesz, memsz, flags, _ = PROGRAM_HEADER.unpack_from(
            data, offset + i * record_size
        )
        if kind != 1 or memsz == 0:
            continue
        if filesz > memsz or start + filesz > len(data) or physical + memsz > 2**32:
            raise ValueError("invalid PT_LOAD segment")
        if flags & 1 and virtual <= entry < virtual + filesz:
            entry_address = physical + entry - virtual
        payload = data[start:start + filesz]
        segments.append((physical, memsz, payload))

    if entry_address is None:
        raise ValueError("entry point does not resolve to a file-backed executable segment")
    segments.sort()
    base = segments[0][0]
    end = max(address + size for address, size, _ in segments)
    if base % 4 or end - base > MAX_IMAGE_BYTES:
        raise ValueError("unaligned base or image exceeds the 16 MiB bound")

    image = bytearray((end - base + 3) & ~3)
    previous_end = base
    for address, size, payload in segments:
        if address < previous_end:
            raise ValueError("overlapping physical load segments")
        image[address - base:address - base + len(payload)] = payload
        previous_end = address + size
    return bytes(image), {"base_address": base, "entry_virtual": entry,
                          "entry_load_address": entry_address, "word_bits": 32,
                          "byte_order": "little", "fill_byte": 0, "size": len(image)}


def write_images(elf_path, output_prefix):
    image, metadata = load_elf(elf_path)
    words = [f"{word:08x}" for (word,) in struct.iter_unpack("<I", image)]
    for suffix, content in {
        ".hex": "\n".join(f"{value:02x}" for value in image) + "\n",
        ".mem": "\n".join(words) + "\n",
        ".coe": "memory_initialization_radix=16;\nmemory_initialization_vector=\n"
                + ",\n".join(words) + ";\n",
        ".json": json.dumps(metadata, indent=2) + "\n",
    }.items():
        output_prefix.with_suffix(suffix).write_text(content, encoding="ascii", newline="\n")
    output_prefix.with_suffix(".bin").write_bytes(image)
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    parser.add_argument("output_prefix", type=Path)
    args = parser.parse_args()
    try:
        write_images(args.elf, args.output_prefix)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
