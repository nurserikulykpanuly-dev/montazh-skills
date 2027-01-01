import sherpa_onnx as S
d='/home/user/montazh-skills/work/vo/pi/asr/';R=S.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.onnx',joiner=d+'joiner.onnx',tokens=d+'tokens.txt',num_threads=4,model_type='nemo_transducer')
def rec(w,sr):
    s=R.create_stream();s.accept_waveform(sr,w);R.decode_stream(s);return s.result
