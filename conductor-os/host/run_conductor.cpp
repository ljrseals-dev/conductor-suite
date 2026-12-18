#include "checkpoint.hpp"
#include "loader.hpp"
#include "pop.hpp"
#include "runtime.hpp"
#include "sol.hpp"
#include <chrono>
#include <cstdio>
#include <iostream>
#include <thread>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "usage: conductor-runtime <game.conductor>\n";
        return 1;
    }

    using namespace conductor;

    Pop pop;
    Sol sol;
    pop.init();

    Loader loader;
    auto game = loader.load(argv[1]);
    if (!game) {
        std::cerr << "load failed: " << game.error() << "\n";
        return 2;
    }

    Runtime rt(pop, sol, *game);
    auto pid = rt.start();
    if (!pid) {
        std::cerr << "start failed: " << pid.error() << "\n";
        return 3;
    }

    std::printf("conductor-runtime: %s (pid=%d, %d fps)\n",
                game->name.c_str(), *pid, game->fps);

    const std::uint64_t frame_ms = 1000 / std::max(1, game->fps);
    std::uint64_t elapsed = 0;
    std::uint64_t next_checkpoint = 600;  // save every 10s at 60fps

    while (true) {
        auto t0 = std::chrono::steady_clock::now();
        rt.tick(frame_ms);
        elapsed += frame_ms;

        if (rt.ticks() >= next_checkpoint) {
            if (save(rt, 0)) {
                std::printf("checkpoint at tick %llu\n",
                            (unsigned long long)rt.ticks());
            }
            next_checkpoint += 600;
        }

        auto dt = std::chrono::steady_clock::now() - t0;
        auto sleep_ms = std::chrono::milliseconds(frame_ms) - dt;
        if (sleep_ms.count() > 0)
            std::this_thread::sleep_for(sleep_ms);
    }
}
