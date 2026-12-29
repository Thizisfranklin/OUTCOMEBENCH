"""Repeat the holdout with the same prompts, sampling seeds and a constrained alphabet."""
import argparse
import hashlib
import json
from pathlib import Path

from research.experiment import cases, predict


MODELS = {
    'constrained': '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db',
    'larger': '6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e',
}


def run(weights, destination, mode):
    from llama_cpp import Llama, LlamaGrammar
    with weights.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if digest != MODELS[mode]:
        raise ValueError('Unexpected model digest')
    model = Llama(model_path=str(weights), n_ctx=512, n_threads=5, n_threads_batch=5, verbose=False)
    grammar = LlamaGrammar.from_string('root ::= [A-G]', verbose=False)

    def constrained(prompt, **kwargs):
        return model(prompt, grammar=grammar, **kwargs)

    temporary = destination.with_suffix('.partial')
    with temporary.open('w') as out:
        for case in cases():
            if case['family'] >= 12:
                for trial in range(5):
                    print(json.dumps(predict(constrained if mode=='constrained' else model, case, trial)), file=out, flush=True)
    temporary.replace(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('weights', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--mode', choices=MODELS,default='constrained')
    args = parser.parse_args()
    run(args.weights, args.destination, args.mode)
