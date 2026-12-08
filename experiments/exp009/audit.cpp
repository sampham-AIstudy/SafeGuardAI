// CPU-only vocabulary, template, grammar and parser checks. No inference context.
#include <cmath>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

#include "chat.h"
#include "llama.h"
#include "nlohmann/json.hpp"

using json = nlohmann::ordered_json;

void require(bool condition, const char * error) {
    if (!condition) {
        throw std::runtime_error(error);
    }
}

bool accepts(const llama_vocab * vocab, const std::string & grammar, const std::string & sample) {
    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
        llama_sampler_init_grammar(vocab, grammar.c_str(), "root"), llama_sampler_free);
    require(bool(sampler), "cannot construct grammar");
    auto tokens = common_tokenize(vocab, sample, false, true);
    auto eog = llama_vocab_eos(vocab);
    require(llama_vocab_is_eog(vocab, eog), "vocabulary lacks EOG");
    tokens.push_back(eog);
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
    require(argc == 2, "usage: audit GGUF < request-and-example.json");
    const auto in = json::parse(std::cin);
    const auto & body = in.at("request");
    const auto final = in.at("example_final").get<std::string>();
    llama_log_set([](ggml_log_level, const char *, void *) {}, nullptr);
    auto params = llama_model_default_params();
    params.vocab_only = true;
    params.n_gpu_layers = 0;
    std::unique_ptr<llama_model, decltype(&llama_model_free)> model(
        llama_model_load_from_file(argv[1], params), llama_model_free);
    require(bool(model), "cannot read GGUF vocabulary");
    const auto * vocab = llama_model_get_vocab(model.get());
    auto tmpls = common_chat_templates_init(model.get(), "");
    common_chat_templates_inputs inputs;
    inputs.messages = common_chat_msgs_parse_oaicompat(body.at("messages"));
    inputs.json_schema = body.at("response_format").at("json_schema").at("schema").dump();
    inputs.reasoning_format = COMMON_REASONING_FORMAT_DEEPSEEK;
    for (const auto & [key, value] : body.at("chat_template_kwargs").items()) {
        inputs.chat_template_kwargs[key] = value.dump();
    }
    const auto formatted = common_chat_templates_apply(tmpls.get(), inputs);
    require(formatted.format == COMMON_CHAT_FORMAT_GPT_OSS
                && formatted.prompt.find("<|start|>developer<|message|>") != std::string::npos
                && formatted.prompt.find("Reasoning: low") != std::string::npos
                && formatted.prompt.ends_with("<|start|>assistant")
                && !formatted.grammar.empty(), "Harmony template or schema grammar inactive");

    const std::string final_prefix = "<|channel|>final<|message|>";
    const std::string analysis_prefix = "<|channel|>analysis<|message|>kiểm ngoại tuyến<|end|><|start|>assistant";
    const auto envelope = analysis_prefix + final_prefix + final;
    require(accepts(vocab, formatted.grammar, final_prefix + final), "grammar rejects direct legal final");
    require(accepts(vocab, formatted.grammar, envelope), "grammar rejects legal analysis plus final");
    require(!accepts(vocab, formatted.grammar, final_prefix + "[]"), "grammar accepts wrong final shape");
    require(!accepts(vocab, formatted.grammar, final), "grammar accepts missing channel");

    common_chat_syntax syntax;
    syntax.format = formatted.format;
    syntax.reasoning_format = COMMON_REASONING_FORMAT_DEEPSEEK;
    syntax.parse_tool_calls = false;
    const auto parsed = common_chat_parse(envelope, false, syntax);
    require(parsed.content == final && parsed.reasoning_content == "kiểm ngoại tuyến",
            "parser did not isolate the exact final");
    std::cout << json{
        {"prompt_tokens", common_tokenize(vocab, formatted.prompt, true, true).size()},
        {"example_tokens_including_eog", 1 + common_tokenize(vocab, envelope, false, true).size()},
        {"template", std::string(common_chat_templates_source(tmpls.get()))},
        {"grammar", "two accepted envelopes and two rejected invalid envelopes"},
        {"parser", "final separated"}
    }.dump() << '\n';
    return 0;
} catch (const std::exception & error) {
    std::cerr << error.what() << '\n';
    return 1;
}
