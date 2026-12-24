import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOAP_MODULE_PATH = PROJECT_ROOT / "src" / "consultation" / "01_soap_structuring.py"

spec = importlib.util.spec_from_file_location("soap_structuring", SOAP_MODULE_PATH)
soap_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(soap_mod)
structure_transcript_to_soap = soap_mod.structure_transcript_to_soap


class ConsultationASRPipeline:
    """
    Pipeline konversi audio rekaman konsultasi dokter (.mp3/.wav/.m4a)
    menjadi transkrip teks menggunakan OpenAI Whisper, lalu langsung
    dikelompokkan ke dalam format medis SOAP.
    """

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._model = None

    def _load_model(self):
        if self._model is None:
            import whisper
            print(f"[*] Memuat model Whisper '{self.model_size}'...")
            self._model = whisper.load_model(self.model_size)
        return self._model

    def transcribe_audio(self, audio_path: str | Path, language: str = "id") -> str:
        path = Path(audio_path)
        if not path.exists():
            raise FileNotFoundError(f"File audio tidak ditemukan: {path}")

        model = self._load_model()
        result = model.transcribe(str(path), language=language, fp16=False)
        return result.get("text", "").strip()

    def process_audio_to_soap(self, audio_path: str | Path, language: str = "id") -> dict:
        raw_transcript = self.transcribe_audio(audio_path, language=language)
        soap = structure_transcript_to_soap(raw_transcript)
        return {
            "audio_file": str(audio_path),
            "language": language,
            "raw_transcript": raw_transcript,
            "soap": soap,
        }


if __name__ == "__main__":
    # Pengujian mode demo (tanpa wajib punya file .mp3 dulu)
    sample_audio = PROJECT_ROOT / "data" / "audio_samples" / "konsultasi_01.mp3"

    if sample_audio.exists():
        pipeline = ConsultationASRPipeline(model_size="base")
        output = pipeline.process_audio_to_soap(sample_audio, language="id")
        print(f"\n[+] File Audio   : {output['audio_file']}")
        print(f"[+] Raw Transcript: {output['raw_transcript']}\n")
        print("=== Hasil SOAP ===")
        for k, v in output["soap"].items():
            print(f"  [{k[0].upper()}] {k.capitalize():10s}: {v}")
    else:
        print(f"[!] Belum ada file audio di: {sample_audio}")
        print("[*] Menjalankan simulasi pipeline teks -> SOAP sebagai uji fungsi...")
        sample_text = (
            "Selamat pagi Bu, keluhan minggu ini sering mual di pagi hari. "
            "Tekanan darah ibu 110 per 70 dan detak jantung janin normal 150 bpm. "
            "Kondisi ibu wajar pada trimester pertama. "
            "Saran saya makan porsi kecil tapi sering dan istirahat cukup."
        )
        soap = structure_transcript_to_soap(sample_text)
        print("\n=== Simulasi Output SOAP ===")
        for k, v in soap.items():
            print(f"  [{k[0].upper()}] {k.capitalize():10s}: {v}")