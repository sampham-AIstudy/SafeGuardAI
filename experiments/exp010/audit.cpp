// EXP-010 offline audit: vocabulary-only tokenization and schema-grammar acceptance.
// Loads the GGUF with vocab_only=true. No inference context, no weights for inference, no server, no GPU.
#include <cmath>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

#include "common.h"
#include "json-schema-to-grammar.h"
#include "llama.h"
#include "nlohmann/json.hpp"

using json = nlohmann::ordered_json;

static void require(bool condition, const char * error) {
    if (!condition) {
        throw std::runtime_error(error);
    }
}

static bool accepts(const llama_vocab * vocab, const std::string & grammar, const std::string & sample) {
    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
        llama_sampler_init_grammar(vocab, grammar.c_str(), "root"), llama_sampler_free);
    require(bool(sampler), "cannot construct grammar");
    auto tokens = common_tokenize(vocab, sample, false, true);
    tokens.push_back(llama_vocab_eos(vocab));
    for (auto token : tokens) {
        llama_token_data candidate{token, 0.f, 0.f};
        llama_token_data_array candidates{&candidate, 1, -1, true};
        llama_sampler_apply(sampler.get(), &candidates);
        if (!std::isfinite(candidate.logit)) {
            return false;
        }
        llama_sampler_accept(sampler.get(), token);
    }
    return true;
}

int main(int argc, char ** argv) try {
    require(argc == 2, "usage: audit GGUF < items.json");
    const auto items = json::parse(std::cin);
    llama_log_set([](ggml_log_level, const char *, void *) {}, nullptr);
    auto params = llama_model_default_params();
    params.vocab_only = true;
    params.n_gpu_layers = 0;
    std::unique_ptr<llama_model, decltype(&llama_model_free)> model(
        llama_model_load_from_file(argv[1], params), llama_model_free);
    require(bool(model), "cannot read GGUF vocabulary");
    const auto * vocab = llama_model_get_vocab(model.get());
    json out = json::array();
    for (const auto & item : items) {
        const auto grammar = json_schema_to_grammar(item.at("schema"));
        json samples = json::array();
        for (const auto & sample : item.at("samples")) {
            const auto value = sample.at("text").get<std::string>();
            samples.push_back({
                {"name", sample.at("name")},
                {"tokens_including_eog", 1 + common_tokenize(vocab, value, false, true).size()},
                {"accepted", accepts(vocab, grammar, value)},
            });
        }
        out.push_back({
            {"name", item.at("name")},
            {"prompt_tokens", common_tokenize(vocab, item.at("prompt").get<std::string>(), true, true).size()},
            {"samples", samples},
        });
    }
    std::cout << out.dump() << '\n';
    return 0;
} catch (const std::exception & error) {
    std::cerr << error.what() << '\n';
    return 1;
}
