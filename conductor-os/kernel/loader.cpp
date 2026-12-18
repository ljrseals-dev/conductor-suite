#include "loader.hpp"
#include <fstream>
#include <sstream>
#include <stdexcept>

namespace conductor {

auto Loader::load(const std::string& path)
    -> std::expected<ConductorGame, std::string> {
    std::ifstream in(path);
    if (!in) return std::unexpected{"cannot open " + path};
    std::ostringstream ss;
    ss << in.rdbuf();
    try {
        return parse(ss.str());
    } catch (const std::exception& e) {
        return std::unexpected{std::string{"parse error: "} + e.what()};
    }
}

auto Loader::parse(const std::string& text) -> ConductorGame {
    ConductorGame g;
    g.raw_json = text;
    // Deliberately minimal: real builds use a proper JSON parser.
    // We only extract the three fields the runtime needs.
    auto find = [&](const std::string& key) -> std::string {
        auto pos = text.find("\"" + key + "\"");
        if (pos == std::string::npos) return "";
        auto colon = text.find(":", pos);
        auto start = text.find_first_not_of(" \t\n\r", colon + 1);
        if (start == std::string::npos) return "";
        char c = text[start];
        if (c == '"') {
            auto end = text.find('"', start + 1);
            return text.substr(start + 1, end - start - 1);
        }
        auto end = text.find_first_of(",}\n", start);
        return text.substr(start, end - start);
    };
    g.name = find("name");
    g.viewport = find("viewport");
    g.fps = std::stoi(find("fps"));
    return g;
}

} // namespace conductor
