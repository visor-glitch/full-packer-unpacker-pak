import binascii
import os
import struct
import zlib
from pathlib import Path
from typing import Optional

CRYPT_KEYS = bytes([
    0x52, 0x41, 0x4C, 0x55, 0x4B, 0x41, 0x54, 0x08, 0xC1, 0x6D, 0x1B, 0x7C, 0x81, 0x8F, 0x3B, 0xE5,
    0xED, 0x27, 0xED, 0x7F, 0xF8, 0xAE, 0x25, 0xEA, 0xC3, 0x79, 0x9B, 0x5A, 0xB9, 0x20, 0x9C, 0x7C,
    0x08, 0xDF, 0x55, 0x23, 0x3A, 0xB3, 0x86, 0xC5, 0xAC, 0xEF, 0x24, 0x5E, 0xAD, 0x42, 0xE7, 0x31,
    0xB7, 0x77, 0xF8, 0x03, 0x8B, 0x67, 0xDC, 0x91, 0xCE, 0xE9, 0xCD, 0x1C, 0xF7, 0x6E, 0x3C, 0x1F,
    0xC5, 0x88, 0x3C, 0xCE, 0x75, 0x2E, 0x28, 0x4F, 0xBC, 0x16, 0x69, 0xB6, 0xAB, 0x0F, 0x1E, 0x3D,
    0xD0, 0x77, 0x7A, 0x00, 0x04, 0xAB, 0x51, 0xDD, 0x62, 0x61, 0xE6, 0x8E, 0xC2, 0x7F, 0x1A, 0xE8,
    0xB2, 0xB5, 0x53, 0x10, 0x24, 0xA8, 0x1C, 0x06, 0x72, 0x47, 0x6D, 0xC3, 0x53, 0x74, 0x1D, 0x60,
    0x19, 0x8F, 0x5D, 0x49, 0x4B, 0x36, 0x3E, 0xE3, 0xBF, 0x19, 0x51, 0x3C, 0x0A, 0x01, 0xC8, 0xA3,
])


def crypt_encrypt(data: bytes) -> bytes:
    out = bytearray(data)
    for i in range(1, len(out)):
        out[i] ^= out[i - 1] ^ CRYPT_KEYS[i % 128]
    return bytes(out)


def crypt_decrypt(data: bytes) -> bytes:
    out = bytearray(data)
    for i in range(len(out) - 1, 0, -1):
        out[i] ^= out[i - 1] ^ CRYPT_KEYS[i % 128]
    return bytes(out)


class EtFile:
    __location: str = ""
    __filedata: bytes = b""
    __filedatacomp: bytes = b""
    __filesize: int = 0
    __filesizecomp: int = 0
    __offset: int = 0
    __alloc_size: int = 0
    __seed: int = 0
    __checksum: int = 0
    __crypted: int = 0

    def __init__(
        self,
        file_name: Optional[str] = None,
        location: Optional[str] = None,
        seed: int = 0,
        checksum: int = 0,
        crypted: int = 0,
    ):
        """
        Initialize file inside pak

        :param file_name: File name to add inside pak
        :type file_name: str

        :param location: Location of file inside pak
        :type location: str
        """

        if file_name is not None:
            try:
                self.__filesize = os.stat(file_name).st_size

                with open(file_name, "rb") as handle:
                    self.__filedata = handle.read(self.__filesize)
            except FileNotFoundError:
                raise FileNotFoundError

            try:
                self.__filedatacomp = zlib.compress(self.__filedata, 1)
            except zlib.error as err:
                raise err

            self.__filesizecomp = len(binascii.hexlify(
                self.__filedatacomp)) // 2

            self.__alloc_size = self.__filesizecomp
        self.__seed = seed
        self.__checksum = checksum
        self.__crypted = crypted

        self.__location = str(location) if location is not None else ""

    def __repr__(self):
        return f"'{self.__location}'"

    def set_offset(self, offset: int):
        """
        A setter for offset

        :param offset: A pointer to the location of compressed data
        :type offset: int
        """

        self.__offset = offset

    def set_file_info(self, filesizecomp: int = None, filesize: int = None,
                      alloc_size: int = None, offset: int = None,
                      filedatacomp: bytes = None, seed: int = None,
                      checksum: int = None, crypted: int = None):
        """
        Set file info

        :param filesizecomp: File size after data is compressed
        :type filesizecomp: int

        :param filesize: File size before data is compressed
        :type filesizecomp: int

        :param alloc_size: Allocation size of compressed data
        :type alloc_size: int

        :param offset: A pointer to the location of compressed data
        :type alloc_size: int

        :param filedatacomp: zlib compressed data
        :type filedatacomp: bytes
        """

        self.__filesizecomp = filesizecomp if filesizecomp is not None else self.__filesizecomp
        self.__filesize = filesize if filesize is not None else self.__filesize
        self.__alloc_size = alloc_size if alloc_size is not None else self.__alloc_size
        self.__offset = offset if offset is not None else self.__offset
        self.__filedatacomp = filedatacomp if filedatacomp is not None else self.__filedatacomp
        self.__seed = seed if seed is not None else self.__seed
        self.__checksum = checksum if checksum is not None else self.__checksum
        self.__crypted = crypted if crypted is not None else self.__crypted

    def get_location(self) -> str:
        """
        A getter for location

        :return: Location of file inside pak
        :rtype: str
        """

        return self.__location

    def get_seed(self) -> int:
        """
        A getter for seed value

        :return: Seed value
        :rtype: int
        """

        return self.__seed

    def get_checksum(self) -> int:
        """
        A getter for checksum value

        :return: Checksum value
        :rtype: int
        """

        return self.__checksum

    def get_crypted(self) -> int:
        """
        A getter for crypted flag

        :return: Crypted flag
        :rtype: int
        """

        return self.__crypted

    def get_alloc_size(self) -> int:
        """
        A getter for allocated size

        :return: Allocated size
        :rtype: int
        """

        return self.__alloc_size

    def get_file_size(self) -> int:
        """
        A getter for file size before compressed

        :return: Size of file before compressed
        :rtype: int
        """

        return self.__filesize

    def get_compressed_file_size(self) -> int:
        """
        A getter for file size after compressed

        :return: Size of file after compressed
        :rtype: int
        """

        return self.__filesizecomp

    def get_decompressed_data(self) -> bytes:
        """
        A getter for the decompressed data

        :return: Decompressed data
        :rtype: bytes
        """

        try:
            comp_len = self.__filesizecomp or self.__alloc_size
            if comp_len == 0:
                return b""
            data = self.__filedatacomp[:comp_len]
            if self.__crypted:
                data = crypt_decrypt(data)
            return zlib.decompress(data)
        except zlib.error as err:
            raise err

    def get_compressed_data(self) -> bytes:
        """
        A getter for the compressed data

        :rtype: bytes
        :return: Compressed data
        """

        return self.__filedatacomp

    def get_file_info(self) -> bytes:
        """
        Get the file information:

        **Location**: Location of file inside pak - FBSTR[256] \n
        **Raw Size**: Size of file after compressed - UINT32 \n
        **Real Size**: Size of file before compressed - UINT32 \n
        **Compressed Size**: Size of file after compressed
        (Should be the same as Raw Size) - UINT32 \n
        **Offset**: Pointer to the location of compressed data - UINT32
        **SeedValue**: ? - UINT32 \n
        **Checksum**: ? - UINT32 \n
        **cReserved**: ? - 36 bytes

        :rtype: bytes
        :return: Compressed data
        """

        name_bytes = self.__location.encode("utf-8", "surrogateescape")[:256]
        data = name_bytes + (struct.pack("<x") * (256 - len(name_bytes)))
        data += struct.pack("<I", int(self.__filesizecomp))
        data += struct.pack("<I", self.__filesize)
        data += struct.pack("<I", int(self.__alloc_size))
        data += struct.pack("<I", self.__offset)
        data += struct.pack("<I", int(self.__seed))
        data += struct.pack("<I", int(self.__checksum))
        data += struct.pack("<I", int(self.__crypted))
        data += struct.pack("<x") * 32
        return data
