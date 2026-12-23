#include <array>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <type_traits>
#include <vector>

#include <cryptopp/osrng.h>
#include <cryptopp/rsa.h>
#include <cryptopp/sha.h>
#include <cryptopp/hkdf.h>
#include <cryptopp/base64.h>

using namespace CryptoPP;

constexpr std::size_t CUBE_DIM = 256;
constexpr std::size_t CUBE_CELLS = CUBE_DIM * CUBE_DIM * CUBE_DIM; // 16,777,216
constexpr std::size_t NUM_SIX_TABLES = 6;

struct HexRangeSpec {
    uint64_t startVal;
    uint64_t endVal;
};

// Six ranges from CubeTables / RubixCubeEngine:
// [0] +X : tblx   (0x000..0x0FF)
// [1] -X : tblx1  (0x100..0x1FF)
// [2] +Y : tblx2  (0x200..0x2FF)
// [3] -Y : tblx3  (0x300..0x3FF)
// [4] +Z : tbly1  (0x400..0x4FD)
// [5] -Z : tbly2  (0x4FE..0x5FE)
constexpr std::array<HexRangeSpec, NUM_SIX_TABLES> SIX_CUBE_RANGES = {{
    {0x000ULL, 0x0FFULL},
    {0x100ULL, 0x1FFULL},
    {0x200ULL, 0x2FFULL},
    {0x300ULL, 0x3FFULL},
    {0x400ULL, 0x4FDULL},
    {0x4FEULL, 0x5FEULL}
}};

using Table256 = std::array<uint64_t, CUBE_DIM>;
using SixCubeTables = std::array<Table256, NUM_SIX_TABLES>;

inline Table256 BuildTableFromRange(const HexRangeSpec& spec)
{
    Table256 tbl{};
    const uint64_t span = (spec.endVal >= spec.startVal)
        ? (spec.endVal - spec.startVal + 1ULL)
        : 1ULL;

    for (std::size_t i = 0; i < CUBE_DIM; ++i) {
        tbl[i] = spec.startVal + (static_cast<uint64_t>(i) % span);
    }
    return tbl;
}

inline SixCubeTables CreateSixCubeTables()
{
    SixCubeTables out{};
    for (std::size_t t = 0; t < NUM_SIX_TABLES; ++t) {
        out[t] = BuildTableFromRange(SIX_CUBE_RANGES[t]);
    }
    return out;
}

inline uint64_t RotL64(uint64_t v, unsigned int s)
{
    s &= 63U;
    return (s == 0U) ? v : ((v << s) | (v >> (64U - s)));
}

// Overlay a positive and negative axis table pair into a single transformed hex word
inline uint64_t OverlayAxisPair(uint64_t posHex, uint64_t negHex, unsigned int negRot)
{
    uint64_t blended = (posHex << 16) | (negHex & 0xFFFFULL);
    return blended ^ RotL64(negHex + posHex, negRot);
}

// Overlay X/(-X), Y/(-Y), and Z/(-Z) across the six tables to produce the 64-bit hex word
inline uint64_t ComputeOverlaidHexWord(
    const SixCubeTables& tables,
    std::size_t x,
    std::size_t y,
    std::size_t z)
{
    const std::size_t nxIdx = (CUBE_DIM - 1) - x;
    const std::size_t nyIdx = (CUBE_DIM - 1) - y;
    const std::size_t nzIdx = (CUBE_DIM - 1) - z;

    const uint64_t xOverlay = OverlayAxisPair(tables[0][x], tables[1][nxIdx], 7U);
    const uint64_t yOverlay = OverlayAxisPair(tables[2][y], tables[3][nyIdx], 19U);
    const uint64_t zOverlay = OverlayAxisPair(tables[4][z], tables[5][nzIdx], 31U);

    return RotL64(xOverlay, 0U) ^ RotL64(yOverlay, 21U) ^ RotL64(zOverlay, 42U);
}

std::string FormatHexWord(uint64_t word, int width = 16)
{
    std::ostringstream oss;
    oss << "0x" << std::uppercase << std::hex
        << std::setw(width) << std::setfill('0') << word;
    return oss.str();
}

template <typename T>
inline T CastOverlaidWord(uint64_t word)
{
    if constexpr (std::is_same_v<T, uint8_t>) {
        return static_cast<uint8_t>(word & 0xFFULL);
    }
    else if constexpr (std::is_same_v<T, uint32_t>) {
        return static_cast<uint32_t>(word & 0xFFFFFFFFULL);
    }
    else if constexpr (std::is_same_v<T, uint64_t>) {
        return word;
    }
    else if constexpr (std::is_floating_point_v<T>) {
        constexpr long double inv2p64 = 1.0L / 18446744073709551616.0L;
        return static_cast<T>(static_cast<long double>(word) * inv2p64);
    }
    else {
        return static_cast<T>(word);
    }
}

template <typename T>
struct Cube256 {
    std::vector<T> data;

    Cube256() : data(CUBE_CELLS) {}

    static inline std::size_t Idx(std::size_t x, std::size_t y, std::size_t z)
    {
        return (x * CUBE_DIM + y) * CUBE_DIM + z;
    }

    void PopulateOverlaid(const SixCubeTables& tables)
    {
        for (std::size_t x = 0; x < CUBE_DIM; ++x) {
            for (std::size_t y = 0; y < CUBE_DIM; ++y) {
                for (std::size_t z = 0; z < CUBE_DIM; ++z) {
                    const uint64_t hexWord = ComputeOverlaidHexWord(tables, x, y, z);
                    data[Idx(x, y, z)] = CastOverlaidWord<T>(hexWord);
                }
            }
        }
    }
};

template <typename T>
RSA::PrivateKey BuildRsaKeyFromCube(
    const Cube256<T>& cube,
    const std::string& formatLabel,
    const std::string& salt = "",
    unsigned int keyBits = 3072)
{
    std::array<byte, SHA256::DIGESTSIZE> digest{};
    SHA256 sha;
    sha.Update(reinterpret_cast<const byte*>(formatLabel.data()), formatLabel.size());
    sha.Update(
        reinterpret_cast<const byte*>(cube.data.data()),
        cube.data.size() * sizeof(T)
    );
    sha.Final(digest.data());

    AutoSeededRandomPool rng;
    SecByteBlock prk(SHA256::DIGESTSIZE);
    HKDF<SHA256> hkdf;

    const byte* saltPtr = salt.empty()
        ? nullptr
        : reinterpret_cast<const byte*>(salt.data());

    hkdf.Extract(
        saltPtr,
        salt.size(),
        digest.data(),
        digest.size(),
        prk.BytePtr(),
        prk.size()
    );

    SecByteBlock okm(64);
    hkdf.Expand(okm.BytePtr(), okm.size(), prk.BytePtr(), prk.size(), nullptr, 0);
    rng.IncorporateEntropy(okm.BytePtr(), okm.size());

    InvertibleRSAFunction rsaParams;
    rsaParams.GenerateRandomWithKeySize(rng, keyBits);

    RSA::PrivateKey privKey(rsaParams);
    if (!privKey.Validate(rng, 3)) {
        throw Exception(Exception::OTHER_ERROR, "RSA private key validation failed.");
    }
    return privKey;
}

std::string ToBase64Der(const RSA::PrivateKey& key)
{
    std::string der, b64;
    StringSink derSink(der);
    key.DEREncode(derSink);

    Base64Encoder enc(new StringSink(b64), true);
    enc.Put(reinterpret_cast<const byte*>(der.data()), der.size());
    enc.MessageEnd();
    return b64;
}

int main()
{
    try {
        SixCubeTables sixTables = CreateSixCubeTables();

        Cube256<uint8_t>  cubeU8;
        Cube256<uint32_t> cubeU32;
        Cube256<uint64_t> cubeU64;
        Cube256<double>   cubeFP;

        cubeU8.PopulateOverlaid(sixTables);
        cubeU32.PopulateOverlaid(sixTables);
        cubeU64.PopulateOverlaid(sixTables);
        cubeFP.PopulateOverlaid(sixTables);

        std::cout << "Sample overlaid hex at (0,0,0): "
                  << FormatHexWord(ComputeOverlaidHexWord(sixTables, 0, 0, 0)) << "\n"
                  << "  U8  value : " << FormatHexWord(cubeU8.data[0], 2) << "\n"
                  << "  U32 value : " << FormatHexWord(cubeU32.data[0], 8) << "\n"
                  << "  U64 value : " << FormatHexWord(cubeU64.data[0], 16) << "\n"
                  << "  FP  value : " << cubeFP.data[0] << "\n\n";

        RSA::PrivateKey rsaKey = BuildRsaKeyFromCube(cubeU64, "U64-XYZ-OVERLAY", "rubixsq-xyz-overlay-v1", 3072);
        std::cout << "Generated " << rsaKey.GetModulus().BitCount() << "-bit RSA key:\n"
                  << ToBase64Der(rsaKey) << "\n";
    }
    catch (const Exception& ex) {
        std::cerr << "Crypto++ error: " << ex.what() << "\n";
        return 1;
    }
    return 0;
}
