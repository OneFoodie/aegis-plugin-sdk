// 最小 C++ 插件示例：stdin 读一行 JSON，stdout 写一行 JSON。
//
// 说明：示例用正则从 requests 的 measures.channel0 取数，避免引入第三方 JSON 依赖；
// 生产插件建议使用 nlohmann/json、RapidJSON 或 Qt JSON 做完整解析。

#include <iostream>
#include <regex>
#include <string>

namespace {

constexpr double kLowMv = 4750.0;
constexpr double kHighMv = 5250.0;

double extractChannel0(const std::string& json)
{
    static const std::regex pattern("\"channel0\"\\s*:\\s*(-?[0-9]+(?:\\.[0-9]+)?)");
    std::smatch match;
    if (std::regex_search(json, match, pattern) && match.size() > 1)
        return std::stod(match[1].str());
    return 0.0;
}

} // namespace

int main()
{
    std::string line;
    std::getline(std::cin, line);

    const double value = extractChannel0(line);
    const bool pass = value >= kLowMv && value <= kHighMv;

    std::cout << "{\"pass\":" << (pass ? "true" : "false")
              << ",\"message\":\"" << (pass ? "voltage in range" : "voltage out of range")
              << "\",\"measures\":{\"value\":" << value << "}}" << std::endl;
    return 0;
}
