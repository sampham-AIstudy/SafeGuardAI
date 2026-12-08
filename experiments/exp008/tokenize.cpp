// Build and link against the existing GGML_CUDA=OFF build only.
// Read vocabulary metadata. Do not load weights or create an inference context.
#include <climits>
#include <iostream>
#include <iterator>
#include <memory>
#include <string>

#include "llama.h"

int main(int argc, char **argv) {
    const std::string mode = argc == 3 ? argv[1] : "";
    if (mode != "prompt" && mode != "completion") {
        std::cerr << "usage: tokenizer prompt|completion <GGUF>; text on stdin\n";
        return 2;
    }
    const bool prompt = mode == "prompt";
    const std::string text(std::istreambuf_iterator<char>(std::cin), {});
    if (text.empty() || text.size() > INT_MAX) {
        std::cerr << "invalid input size\n";
        return 2;
    }
    llama_log_set([](ggml_log_level, const char *, void *) {}, nullptr);
    auto params = llama_model_default_params();
    params.vocab_only = true;
    params.n_gpu_layers = 0;
    std::unique_ptr<llama_model, decltype(&llama_model_free)> model(
        llama_model_load_from_file(argv[2], params), llama_model_free
    );
    if (!model) {
        std::cerr << "failed to read GGUF vocabulary\n";
        return 1;
    }
    const auto * vocab = llama_model_get_vocab(model.get());
    if (!prompt && !llama_vocab_is_eog(vocab, llama_vocab_eos(vocab))) {
        std::cerr << "GGUF vocabulary has no usable end-of-generation token\n";
        return 1;
    }
    const int count = llama_tokenize(vocab, text.data(), static_cast<int>(text.size()),
                                     nullptr, 0, prompt, prompt);
    if (count >= 0 || count == INT_MIN) {
        std::cerr << "failed to count tokens\n";
        return 1;
    }
    // The server counts the sampled end-of-generation token in tokens_predicted.
    std::cout << (prompt ? -count : 1LL - count) << '\n';
}
