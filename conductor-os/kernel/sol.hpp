#pragma once
#include <array>
#include <cstdint>
#include <span>

namespace conductor {

inline constexpr std::size_t SWAP_SLOTS = 8;
inline constexpr std::size_t IMAGE_SIZE = 64 * 1024;  // 64 KB core image

class Sol {
public:
    using Slot = std::array<std::uint8_t, IMAGE_SIZE>;

    Sol() = default;

    auto push(int pid, std::span<const std::uint8_t> image) -> int;
    auto pop(int pid, std::span<std::uint8_t> image) const -> bool;
    auto has(int pid) const noexcept -> bool;
    auto free_slot(int pid) -> void;
    auto count() const noexcept -> int;

private:
    std::array<Slot, SWAP_SLOTS>      slots_{};
    std::array<int, SWAP_SLOTS>       owner_{};
    std::array<std::size_t, SWAP_SLOTS> sizes_{};
    std::array<bool, SWAP_SLOTS>      used_{};

    auto find_slot(int pid) const noexcept -> int;
};

} // namespace conductor
