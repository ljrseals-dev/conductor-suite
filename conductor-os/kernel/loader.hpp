#pragma once
#include <expected>
#include <cstdint>
#include <string>
#include <vector>

namespace conductor {

// Minimal JSON-like representation. Real builds should use a proper parser;
// this keeps the kernel dependency-free.
struct ConductorGame {
    std::string               name;
    std::string               viewport;
    int                       fps;
    std::vector<std::string>  entity_ids;
    std::string               raw_json;
};

class Loader {
public:
    auto load(const std::string& path)
        -> std::expected<ConductorGame, std::string>;

private:
    auto parse(const std::string& text) -> ConductorGame;
};

} // namespace conductor
