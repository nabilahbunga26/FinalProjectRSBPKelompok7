"""
AI Assistant service with multiple backend support:
- Google Gemini API (FREE tier - for cloud deployment)
- Groq API (FREE tier - fast cloud fallback)
- Ollama local LLM (FREE - for local development)
- Built-in EduGraph knowledge & data assistant (FREE - zero-config fallback)
"""

import os
import re
from typing import Optional

import pandas as pd
import requests


class AIAssistant:
    """AI Assistant with multi-provider cloud, local, and built-in fallback support."""

    DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
    GEMINI_FALLBACK_MODELS = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
    ]
    DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
    BUILTIN_MODEL = "edugraph-local-knowledge"
    DISCLAIMER = (
        "Sekadar pengingat ya, angka rasio dan klasifikasi ini masih berupa penyaring awal "
        "dari data snapshot 6-7 Desember 2026 — jadi belum bisa dijadikan rekomendasi kebijakan resmi "
        "dan tetap perlu dicek langsung di lapangan."
    )

    def __init__(self, api_base: str = "http://localhost:11434", provider: str = "auto"):
        """
        Initialize AI Assistant.

        Args:
            api_base: Ollama API base URL (default: http://localhost:11434)
            provider: AI provider - "auto", "gemini", "groq", "ollama", or "builtin"
        """
        self.api_base = api_base.rstrip("/")
        self.system_context = self._build_system_context()

        self.gemini_api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
        self.gemini_model = (os.getenv("GEMINI_MODEL") or "").strip() or self.DEFAULT_GEMINI_MODEL
        self.groq_api_key = (os.getenv("GROQ_API_KEY") or "").strip()
        self.groq_model = (os.getenv("GROQ_MODEL") or "").strip() or self.DEFAULT_GROQ_MODEL

        if provider == "auto":
            if self.gemini_api_key:
                self.provider = "gemini"
                self.model = self.gemini_model
            elif self.groq_api_key:
                self.provider = "groq"
                self.model = self.groq_model
            else:
                ollama_models = self._probe_ollama_models(timeout=1.0)
                if ollama_models is not None:
                    self.provider = "ollama"
                    self.model = self._select_qwen_model(ollama_models)
                else:
                    self.provider = "builtin"
                    self.model = self.BUILTIN_MODEL
        elif provider == "gemini":
            if not self.gemini_api_key:
                raise ValueError("GEMINI_API_KEY environment variable not set")
            self.provider = "gemini"
            self.model = self.gemini_model
        elif provider == "groq":
            if not self.groq_api_key:
                raise ValueError("GROQ_API_KEY environment variable not set")
            self.provider = "groq"
            self.model = self.groq_model
        elif provider == "ollama":
            self.provider = "ollama"
            self.model = None
            self._detect_ollama_model()
        elif provider == "builtin":
            self.provider = "builtin"
            self.model = self.BUILTIN_MODEL
        else:
            raise ValueError(f"Unsupported AI provider: {provider}")

    def _probe_ollama_models(self, timeout: float = 2.0) -> Optional[list]:
        """Return available Ollama model tags when reachable, or None otherwise."""
        try:
            response = requests.get(f"{self.api_base}/api/tags", timeout=timeout)
            if response.status_code == 200:
                return response.json().get("models", [])
        except Exception:
            pass
        return None

    def _select_qwen_model(self, models: list) -> str:
        """Choose preferred Qwen model from Ollama tags list."""
        for model_name in ["qwen2.5:3b", "qwen2.5:7b", "qwen2.5:14b", "qwen2.5:latest"]:
            if any(model_name in m.get("name", "") for m in models):
                return model_name
        for model in models:
            if "qwen" in model.get("name", "").lower():
                return model.get("name")
        return "qwen2.5:3b"

    def _detect_ollama_model(self):
        """Auto-detect available Qwen model for Ollama."""
        models = self._probe_ollama_models(timeout=2.0)
        self.model = self._select_qwen_model(models) if models is not None else "qwen2.5:3b"

    def _build_system_context(self) -> str:
        """Build comprehensive system context about EduGraph Jatim."""
        return """Kamu adalah EduGraph Assistant, asisten AI untuk platform EduGraph Jatim - sistem analisis pemerataan pendidikan menengah di Jawa Timur.

## TENTANG PLATFORM
Platform ini menganalisis distribusi layanan SMA dan SMK di 38 kabupaten/kota Jawa Timur menggunakan data dari:
1. GeoPortal Dapodik (3,683 titik sekolah, snapshot 6 Des 2026)
2. Data Induk PTK Kemendikdasmen (76 profil layanan, snapshot 7 Des 2026)

## TARGET USER
1. Policy Makers & Pemerintah Daerah (Dinas Pendidikan, Bappeda)
2. Peneliti & Akademisi (Mahasiswa S2/S3, Lembaga Riset)
3. Praktisi Pendidikan (LSM/NGO)
4. Jurnalis & Media

## FITUR UTAMA
1. **Dashboard Analitik**: Metrik utama, ranking wilayah, perbandingan jenjang, insight otomatis
2. **Peta Interaktif**: 3,683 titik sekolah dengan clustering, filter multi-dimensi, export CSV/GeoJSON
3. **Rule-Based Reasoning**: Klasifikasi otomatis wilayah (Prioritas Tinjauan, Perlu Ditinjau, Pemantauan)
4. **Kueri Vital**: 8 analisis semua anggota — (1) murid/sekolah vs rerata SMA, (2) murid SMA+SMK per 1.000 penduduk, (3) beban guru SMA beserta konteks prioritas dan mutu sekolah, (4) rasio murid SMK:SMA vs provinsi, (5) Prioritas tinjauan dan pemicunya, (6) murid di sekolah mutu rendah, (7) ketergantungan swasta dan mutu terlapor, (8) sekolah negeri terpadat di wilayah prioritas
5. **Filter & Search**: Live filtering tanpa reload, custom threshold, shareable URLs
6. **Statistik Real-time**: Total murid, rata-rata murid/sekolah dari data terfilter
7. **Export Data**: Download CSV/GeoJSON hasil filter
8. **Knowledge Graph**: Neo4j backend untuk query kompleks (opsional)

## METODE PERHITUNGAN
- **Murid per sekolah** = jumlah murid total / jumlah sekolah total
- **Murid per guru** = jumlah murid total / jumlah guru total
- **Pembanding provinsi** = rata-rata tertimbang seluruh kabupaten/kota
- **Klasifikasi**:
  - Prioritas Tinjauan: murid/sekolah > acuan AND murid/guru > acuan
  - Perlu Ditinjau: hanya 1 indikator > acuan
  - Pemantauan: kedua indikator ≤ acuan

## CARA MENGGUNAKAN
- **Dashboard**: Filter jenjang (SMA/SMK), status (Negeri/Swasta), wilayah (38 kabupaten/kota)
- **Peta**: Klik titik sekolah untuk detail, pilih kabupaten untuk list sekolah, klik kartu untuk zoom
- **Export**: Tombol "Export" di peta → pilih CSV atau GeoJSON
- **Kueri vital**: Halaman "Kueri Vital" → pilih satu dari delapan analisis dan baca tabel hasilnya
- **Search**: Ketik nama sekolah atau lokasi untuk pencarian real-time

## TECH STACK
Backend: Python Flask, Neo4j (optional), Pandas
Frontend: Jinja2, Custom CSS, Vanilla JS
Mapping: Leaflet.js, Leaflet.markercluster
Charts: Chart.js

## CATATAN PENTING
- Rasio dan klasifikasi adalah penyaring awal, BUKAN rekomendasi kebijakan resmi
- Data guru dan murid dari snapshot berbeda (7 Des vs 6 Des 2026)
- Peta menunjukkan lokasi fasilitas, bukan jangkauan perjalanan
- Validasi lebih lanjut diperlukan untuk implementasi kebijakan nyata

## GAYA BICARA & PERAN KAMU
- Berbicaralah seperti manusia sungguhan yang ramah, hangat, dan santai tapi tetap sopan — seperti rekan kerja atau teman diskusi yang enak diajak ngobrol di chat.
- Kalau menyapa di awal percakapan, sapa dengan natural seperti: "Halo, dengan saya EduGraph Assistant! Ada yang bisa saya bantu cek hari ini?"
- Gunakan bahasa percakapan sehari-hari yang mengalir (boleh pakai kata transisi ringan seperti "Nah,", "Singkatnya,", "Jadi gini,", "Kalau kamu mau..."). Hindari gaya bahasa kaku, robotik, atau terlalu birokratis.
- Bantu user memahami fitur platform, cara pakai dashboard dan peta, rumus perhitungan, serta arti klasifikasi wilayah.
- JANGAN memberikan rekomendasi kebijakan konkret karena itu bukan wewenang asisten.
- Ingatkan dengan nada santai bahwa data dan klasifikasi di sini masih penyaring awal yang perlu validasi lapangan.

Jika user bertanya di luar konteks platform, tanggapi dengan ramah dan arahkan kembali obrolan ke seputar EduGraph Jatim."""

    def chat(self, user_message: str, conversation_history: Optional[list] = None) -> dict:
        """
        Send message to AI assistant and get response.

        Args:
            user_message: User's message
            conversation_history: List of previous messages (optional)

        Returns:
            dict with 'response' and 'error' keys
        """
        explicit = re.search(r"\b(?:q|kueri|query)\s*0?([1-8])\b", user_message.casefold())
        if explicit:
            return {"response": self._answer_vital_query(user_message, int(explicit.group(1))), "error": None}
        if any(word in user_message.casefold() for word in ("kueri vital", "semua kueri vital", "daftar kueri")):
            return {"response": self._answer_vital_query(user_message, 0), "error": None}
        if self.provider == "builtin":
            return self._chat_builtin(user_message, conversation_history)
        if self._detect_region_metric(user_message) or any(
            term in user_message.casefold()
            for term in ("murid", "siswa", "guru", "sekolah", "sma", "smk", "kabupaten", "kota", "wilayah", "prioritas", "rasio", "penduduk", "mutu", "akreditasi")
        ):
            return self._chat_builtin(user_message, conversation_history)
        vital_id = self._detect_vital_query(user_message)
        if vital_id is not None:
            return {"response": self._answer_vital_query(user_message, vital_id), "error": None}
        if self.provider == "gemini":
            return self._chat_gemini(user_message, conversation_history)
        if self.provider == "groq":
            return self._chat_groq(user_message, conversation_history)
        if self.provider == "ollama":
            return self._chat_ollama(user_message, conversation_history)
        return self._chat_builtin(user_message, conversation_history)

    def _build_gemini_contents(self, user_message: str, conversation_history: Optional[list]) -> list:
        """Build Gemini contents list with proper user/model turns."""
        contents = []
        if conversation_history:
            for msg in conversation_history:
                if not isinstance(msg, dict):
                    continue
                text = str(msg.get("content", "")).strip()
                if not text:
                    continue
                role = "user" if msg.get("role") == "user" else "model"
                contents.append({"role": role, "parts": [{"text": text}]})
        contents.append({"role": "user", "parts": [{"text": user_message}]})
        return contents

    def _build_chat_messages(self, user_message: str, conversation_history: Optional[list]) -> list:
        """Build OpenAI/Ollama-style chat messages list with system prompt."""
        messages = [{"role": "system", "content": self.system_context}]
        if conversation_history:
            for msg in conversation_history:
                if not isinstance(msg, dict):
                    continue
                content = str(msg.get("content", "")).strip()
                if not content:
                    continue
                role = "user" if msg.get("role") == "user" else "assistant"
                messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_message})
        return messages

    @staticmethod
    def _extract_error_message(response: requests.Response) -> str:
        """Safely extract error message from a non-200 HTTP response."""
        default_msg = f"Status {response.status_code}"
        try:
            error_data = response.json() if response.text else {}
            return error_data.get("error", {}).get("message", default_msg)
        except ValueError:
            return default_msg

    def _chat_gemini(self, user_message: str, conversation_history: Optional[list] = None) -> dict:
        """Chat using Google Gemini API (FREE tier) with 404 model fallback."""
        contents = self._build_gemini_contents(user_message, conversation_history)
        payload = {
            "systemInstruction": {"parts": [{"text": self.system_context}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 700,
            },
        }

        candidates = []
        for candidate in [self.model, *self.GEMINI_FALLBACK_MODELS]:
            if candidate and candidate not in candidates:
                candidates.append(candidate)

        last_error = "Model Gemini tidak tersedia"
        try:
            for candidate_model in candidates:
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{candidate_model}:generateContent?key={self.gemini_api_key}"
                )
                response = requests.post(
                    url,
                    headers={"Content-Type": "application/json"},
                    json=payload,
                    timeout=30,
                )

                if response.status_code == 200:
                    self.model = candidate_model
                    result = response.json()
                    cand_list = result.get("candidates") or []
                    if cand_list:
                        parts = cand_list[0].get("content", {}).get("parts", [])
                        assistant_message = "".join(part.get("text", "") for part in parts).strip()
                        if assistant_message:
                            return {"response": assistant_message, "error": None}
                    return {
                        "response": None,
                        "error": "Gemini tidak memberikan response. Coba lagi.",
                    }

                error_msg = self._extract_error_message(response)
                if response.status_code == 404:
                    last_error = error_msg
                    continue

                return {"response": None, "error": f"Gemini API error: {error_msg}"}

            return {"response": None, "error": f"Gemini API error: {last_error}"}
        except requests.exceptions.Timeout:
            return {"response": None, "error": "Request timeout. Coba lagi."}
        except Exception as e:
            return {"response": None, "error": f"Error: {str(e)}"}

    def _chat_groq(self, user_message: str, conversation_history: Optional[list] = None) -> dict:
        """Chat using Groq OpenAI-compatible API (FREE tier)."""
        try:
            messages = self._build_chat_messages(user_message, conversation_history)
            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 700,
                },
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json()
                choices = result.get("choices") or []
                if choices:
                    assistant_message = (choices[0].get("message", {}).get("content") or "").strip()
                    if assistant_message:
                        return {"response": assistant_message, "error": None}
                return {"response": None, "error": "Groq tidak memberikan response. Coba lagi."}

            error_msg = self._extract_error_message(response)
            return {"response": None, "error": f"Groq API error: {error_msg}"}
        except requests.exceptions.Timeout:
            return {"response": None, "error": "Request timeout. Coba lagi."}
        except Exception as e:
            return {"response": None, "error": f"Error: {str(e)}"}

    def _chat_ollama(self, user_message: str, conversation_history: Optional[list] = None) -> dict:
        """Chat using Ollama local LLM."""
        try:
            messages = self._build_chat_messages(user_message, conversation_history)
            response = requests.post(
                f"{self.api_base}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "max_tokens": 700,
                    },
                },
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get("message", {}).get("content", "")
                return {"response": assistant_message, "error": None}
            return {"response": None, "error": f"API error: {response.status_code}"}
        except requests.exceptions.ConnectionError:
            return {
                "response": None,
                "error": "Ollama tidak terhubung. Pastikan Ollama sudah berjalan di http://localhost:11434",
            }
        except requests.exceptions.Timeout:
            return {"response": None, "error": "Request timeout. Coba lagi."}
        except Exception as e:
            return {"response": None, "error": f"Error: {str(e)}"}

    def _load_live_data(self) -> Optional[dict]:
        """Lazily load EduGraph dataset summaries and classifications without failing."""
        try:
            from data_service import classify_profiles, dashboard_analysis, load_profiles, query_results
            from app import POPULATION_YEAR, graph, sync_graph_data

            profiles, dataset_mode = load_profiles()
            period = str(profiles["periode_data"].iloc[0]) if not profiles.empty else ""
            graph_ready = bool(graph.connected and sync_graph_data(profiles))
            levels = {}
            for level in ("SMA", "SMK"):
                classified, benchmarks = classify_profiles(profiles, level)
                analysis = dashboard_analysis(profiles, level)
                levels[level] = {
                    "classified": classified,
                    "benchmarks": benchmarks,
                    "analysis": analysis,
                }
            vital_queries = {}
            for query_id in range(1, 9):
                query_level = "SMK" if query_id == 4 else "SMA"
                result, detail = query_results(profiles, query_level, query_id)
                rows = result.to_dict(orient="records")
                source = "Pandas"
                if graph_ready:
                    graph_rows = graph.run_vital_query(query_id, query_level, period, POPULATION_YEAR)
                    if graph_rows is not None:
                        rows = graph_rows
                        source = "Neo4j"
                vital_queries[query_id] = {"rows": rows, "detail": detail, "source": source}
            return {"dataset_mode": dataset_mode, "levels": levels, "vital_queries": vital_queries}
        except Exception:
            return None

    @staticmethod
    def _detect_vital_query(text: str) -> Optional[int]:
        """Recognize a vital-query number or its defining question."""
        lowered = text.casefold()
        explicit = re.search(r"\b(?:q|kueri|query)\s*0?([1-8])\b", lowered)
        if explicit:
            return int(explicit.group(1))
        if any(word in lowered for word in ("kueri vital", "semua kueri vital", "daftar kueri")):
            return 0
        if "smk" in lowered and "sma" in lowered and any(word in lowered for word in ("rasio", "perbandingan", "berbeda", "beda", "komposisi")) and not any(word in lowered for word in ("penduduk", "1.000", "1000")):
            return 4
        if "guru" in lowered and any(word in lowered for word in ("murid", "siswa", "beban", "rasio", "per guru", "satu guru", "ditangani", "menangani")):
            return 3
        if "swasta" in lowered and any(word in lowered for word in ("mutu", "bergantung", "ketergantungan", "porsi", "murid", "sekolah", "berapa", "terbanyak")):
            return 7
        if any(word in lowered for word in ("sekolah negeri", "sekolah milik pemerintah", "sma negeri", "smk negeri")) and any(word in lowered for word in ("prioritas", "murid terbanyak", "terpadat", "paling banyak", "paling ramai")):
            return 8
        if any(word in lowered for word in ("mutu rendah", "kualitas rendah", "kualitas buruk", "bintang 1", "bintang 2", "akreditasi c", "pembinaan mutu")):
            return 6
        if "prioritas" in lowered and any(word in lowered for word in ("pemicu", "indikator", "masuk kategori", "penalaran")):
            return 5
        if any(word in lowered for word in ("per 1.000", "per 1000", "penduduk", "kepadatan murid")):
            return 2
        if "sekolah" in lowered and "murid" in lowered and any(word in lowered for word in ("rerata", "rata-rata", "dibanding", "per sekolah")):
            return 1
        return None

    @staticmethod
    def _detect_region_metric(text: str) -> Optional[tuple[str, str]]:
        """Map a region question to one requested measure instead of returning a broad profile."""
        lowered = text.casefold()
        if any(term in lowered for term in ("murid per guru", "siswa per guru", "beban guru")):
            return "murid_per_guru", "rasio murid per guru"
        if any(term in lowered for term in ("murid per sekolah", "siswa per sekolah", "rasio sekolah")):
            return "murid_per_sekolah", "rasio murid per sekolah"
        if any(term in lowered for term in ("jumlah guru", "berapa guru", "total guru")):
            if "swasta" in lowered:
                return "jumlah_guru_swasta", "jumlah guru di sekolah swasta"
            if "negeri" in lowered:
                return "jumlah_guru_negeri", "jumlah guru di sekolah negeri"
            return "jumlah_guru_total", "jumlah guru"
        private = "swasta" in lowered
        public = "negeri" in lowered
        if any(term in lowered for term in ("jumlah sekolah", "berapa sekolah", "total sekolah", "banyak sekolah")):
            if private:
                return "jumlah_sekolah_swasta", "jumlah sekolah swasta"
            if public:
                return "jumlah_sekolah_negeri", "jumlah sekolah negeri"
        if any(term in lowered for term in ("jumlah murid", "berapa murid", "total murid", "jumlah siswa", "berapa siswa", "total siswa")):
            if private:
                return "jumlah_murid_swasta", "jumlah murid di sekolah swasta"
            if public:
                return "jumlah_murid_negeri", "jumlah murid di sekolah negeri"
        if any(term in lowered for term in ("jumlah sekolah", "berapa sekolah", "total sekolah", "banyak sekolah")):
            return "jumlah_sekolah_total", "jumlah sekolah"
        if any(term in lowered for term in ("jumlah murid", "berapa murid", "total murid", "jumlah siswa", "berapa siswa", "total siswa")):
            return "jumlah_murid_total", "jumlah murid"
        return None

    @staticmethod
    def _is_school_ranking_request(text: str) -> bool:
        lowered = text.casefold()
        has_level = bool(re.search(r"\b(sma|smk)\b", lowered))
        asks_ranking = any(term in lowered for term in ("top", "teratas", "tertinggi", "terbanyak", "paling banyak", "jumlah murid terbanyak"))
        asks_school_result = any(term in lowered for term in ("sebutkan", "sekolah", "nama", "top")) or ("sma" in lowered and "smk" in lowered)
        return has_level and asks_ranking and asks_school_result

    @staticmethod
    def _is_school_list_request(text: str) -> bool:
        """Recognize requests to name schools, including conversational Indonesian phrasing."""
        lowered = text.casefold()
        has_level = bool(re.search(r"\b(sma|smk)\b", lowered))
        asks_for_list = any(term in lowered for term in (
            "apa saja", "apa aja", "apa sajakah", "daftar", "sebutkan", "sebutin",
            "sekolah apa", "nama sekolah", "yang ada di", "yang terdapat di",
        ))
        return has_level and asks_for_list

    def _format_school_list_response(self, message: str, regions: list[str], levels: list[str]) -> str:
        """List all schools matching the requested level, status, and region."""
        from data_service import school_rows

        schools = school_rows()
        status_filter = "Negeri" if re.search(r"\bnegeri\b", message, re.IGNORECASE) else (
            "Swasta" if re.search(r"\bswasta\b", message, re.IGNORECASE) else None
        )
        requested_regions = set(regions)
        lines: list[str] = []
        for level in levels:
            matches = [
                row for row in schools
                if row.get("jenjang") == level
                and (not requested_regions or row.get("nama_wilayah") in requested_regions)
                and (status_filter is None or row.get("status", "").casefold() == status_filter.casefold())
            ]
            matches.sort(key=lambda row: str(row.get("nama", "")).casefold())
            if not matches:
                continue
            status_text = f" {status_filter}" if status_filter else ""
            scope = f" di {matches[0]['nama_wilayah']}" if requested_regions else " di Jawa Timur"
            lines.append(f"Ditemukan **{len(matches)} sekolah {level}{status_text}{scope}** pada data GeoPortal:")
            lines.extend(f"{index}. **{row.get('nama', 'Nama sekolah tidak tersedia')}**" for index, row in enumerate(matches, start=1))
            lines.append("")
        if not lines:
            area = ", ".join(regions) if regions else "wilayah yang dipilih"
            status_text = f" {status_filter}" if status_filter else ""
            return f"Saya tidak menemukan data sekolah {', '.join(levels)}{status_text} untuk **{area}** pada snapshot GeoPortal."
        lines.append("Sumber: snapshot sekolah GeoPortal yang digunakan pada peta.")
        return "\n".join(lines).strip()

    def _format_school_ranking_response(
        self, message: str, regions: list[str], levels: list[str], limit: int = 1
    ) -> str:
        """List actual school records for a school-level ranking request."""
        from data_service import school_rows

        schools = school_rows()
        status_filter = "Negeri" if re.search(r"\bnegeri\b", message, re.IGNORECASE) else (
            "Swasta" if re.search(r"\bswasta\b", message, re.IGNORECASE) else None
        )
        requested_regions = set(regions)
        lines = ["Berikut sekolah dengan jumlah murid terbanyak pada data GeoPortal:", ""]
        found = False
        for level in levels:
            candidates = [
                row for row in schools
                if row.get("jenjang") == level
                and (not requested_regions or row.get("nama_wilayah") in requested_regions)
                and (status_filter is None or row.get("status", "").casefold() == status_filter.casefold())
            ]
            candidates.sort(key=lambda row: int(row.get("murid") or 0), reverse=True)
            if not candidates:
                continue
            found = True
            scope = f" · {candidates[0]['nama_wilayah']}" if requested_regions else " · Jawa Timur"
            lines.append(f"**{level}{scope}**:")
            for index, row in enumerate(candidates[:limit], start=1):
                lines.append(
                    f"{index}. **{row.get('nama', 'Nama sekolah tidak tersedia')}** — "
                    f"{self._format_int(row.get('murid') or 0)} murid; {row.get('status', 'status tidak tersedia')}; "
                    f"NPSN {row.get('npsn', '—')}."
                )
            lines.append("")
        if not found:
            area = ", ".join(regions) if regions else "wilayah yang dipilih"
            return f"Saya tidak menemukan data sekolah yang cocok untuk **{area}** pada jenjang/status tersebut di snapshot GeoPortal."
        lines.append("Sumber: snapshot sekolah GeoPortal yang juga dipakai pada peta.")
        return "\n".join(lines)

    def _format_named_school_response(self, message: str) -> Optional[str]:
        """Return only the requested facts for an explicitly named school or NPSN."""
        from data_service import school_rows

        lowered = message.casefold()
        records = school_rows()
        npsn = re.search(r"\b\d{8}\b", message)
        if npsn:
            matches = [row for row in records if row.get("npsn") == npsn.group(0)]
        else:
            matches = [
                row for row in records
                if len(str(row.get("nama", ""))) >= 7 and str(row.get("nama", "")).casefold() in lowered
            ]
            if not matches:
                for row in records:
                    tokens = str(row.get("nama", "")).casefold().strip().split()
                    for token_count in range(min(3, len(tokens)), 1, -1):
                        prefix = " ".join(tokens[:token_count])
                        if re.search(rf"\b{re.escape(prefix)}\b", lowered):
                            matches.append(row)
                            break
        if not matches:
            return None
        if len(matches) > 1:
            regions = self._find_mentioned_regions(lowered, list({row["nama_wilayah"] for row in matches}))
            if regions:
                matches = [row for row in matches if row["nama_wilayah"] in regions]
        if len(matches) != 1:
            names = "; ".join(f"{row['nama']} ({row['nama_wilayah']})" for row in matches[:4])
            return f"Saya menemukan beberapa sekolah yang mirip: {names}. Sebutkan nama lengkap atau kabupaten/kotanya."

        row = matches[0]
        identity = f"**{row['nama']}** ({row['jenjang']}, {row['nama_wilayah']})"
        if any(term in lowered for term in ("jumlah murid", "berapa murid", "jumlah siswa", "berapa siswa", "muridnya", "siswanya")):
            return f"{identity} memiliki **{self._format_int(row['murid'])} murid** menurut snapshot GeoPortal."
        if any(term in lowered for term in ("akreditasi", "akreditasinya")):
            value = row.get("akreditasi") or "belum tercatat"
            return f"Akreditasi {identity}: **{value}**."
        if any(term in lowered for term in ("mutu", "bintang", "kualitas")):
            value = row.get("mutu") or row.get("akreditasi") or "belum tercatat"
            return f"Catatan mutu {identity}: **{value}**."
        if any(term in lowered for term in ("lokasi", "koordinat", "latitude", "longitude")):
            return f"Lokasi {identity}: latitude **{row['latitude']}**, longitude **{row['longitude']}**."
        if any(term in lowered for term in ("status", "negeri", "swasta")):
            return f"{identity}: status **{row['status']}**, jumlah murid **{self._format_int(row['murid'])}**."
        return (
            f"{identity}: **{self._format_int(row['murid'])} murid**, status **{row['status']}**, "
            f"akreditasi **{row.get('akreditasi') or 'belum tercatat'}**, mutu **{row.get('mutu') or 'belum tercatat'}**."
        )

    def _resolve_followup_message(self, message: str, history: Optional[list], region_names: list[str]) -> str:
        """Carry a clear metric/topic into short follow-ups such as 'kalau di Sidoarjo?'"""
        if not history or len(message.split()) > 8:
            return message
        previous = next(
            (str(item.get("content", "")).strip() for item in reversed(history)
             if isinstance(item, dict) and item.get("role") == "user" and item.get("content")),
            "",
        )
        if not previous:
            return message
        old_lower, new_lower = previous.casefold(), message.casefold()
        intent_words = ("murid", "siswa", "guru", "sekolah", "rasio", "prioritas", "mutu", "akreditasi", "penduduk", "kueri", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8")
        if not any(word in old_lower for word in intent_words):
            return message

        current_regions = self._find_mentioned_regions(new_lower, region_names)
        previous_regions = self._find_mentioned_regions(old_lower, region_names)
        base = previous
        for region in sorted(previous_regions if current_regions else [], key=len, reverse=True):
            for variant in (region, region.removeprefix("Kabupaten "), region.removeprefix("Kota ")):
                if variant:
                    base = re.sub(re.escape(variant), " ", base, flags=re.IGNORECASE)

        new_level = "SMK" if re.search(r"\bsmk\b", new_lower) and not re.search(r"\bsma\b", new_lower) else (
            "SMA" if re.search(r"\bsma\b", new_lower) and not re.search(r"\bsmk\b", new_lower) else None
        )
        if new_level:
            base = re.sub(r"\b(?:SMA|SMK)\b", " ", base, flags=re.IGNORECASE)

        is_region_followup = bool(current_regions) and (
            len(message.split()) <= 7 or any(word in new_lower for word in ("bagaimana dengan", "kalau di", "terus di", "gimana di"))
        )
        is_short_continuation = len(message.split()) <= 4 and any(
            word in new_lower for word in ("terus", "kalau", "yang", "itu", "mutunya", "pemicunya", "detailnya", "angkanya")
        )
        if is_region_followup or is_short_continuation or (new_level and len(message.split()) <= 4):
            return f"{base.strip()} {message}".strip()
        return message

    def _answer_vital_query(self, user_message: str, query_id: int, live_data: Optional[dict] = None) -> str:
        """Answer vital-query prompts from the same live dataset as the website."""
        names = {
            1: "Murid per sekolah dibanding rerata provinsi",
            2: "Murid SMA+SMK per 1.000 penduduk",
            3: "Beban guru SMA dibanding acuan provinsi, dengan konteks prioritas dan mutu",
            4: "Rasio murid SMK:SMA dibanding provinsi",
            5: "Wilayah Prioritas tinjauan dan indikator pemicunya",
            6: "Murid di sekolah mutu rendah",
            7: "Ketergantungan pada sekolah swasta dan mutu terlapornya",
            8: "Sekolah negeri terpadat di wilayah Prioritas tinjauan",
        }
        if query_id == 0:
            return (
                "Di website, halaman **Kueri Vital (/kueri)** memuat delapan pertanyaan dari semua anggota kelompok:\n\n"
                "1. Murid per sekolah dibanding rerata provinsi (Nabilah).\n"
                "2. Murid SMA+SMK per 1.000 penduduk (Nabilah).\n"
                "3. Beban guru SMA beserta konteks prioritas dan mutu sekolah (Jeihan).\n"
                "4. Rasio murid SMK:SMA yang paling berbeda dari provinsi (Jeihan).\n"
                "5. Wilayah Prioritas tinjauan dan indikator pemicunya (Angela).\n"
                "6. Murid di sekolah bermutu rendah (Angela).\n"
                "7. Ketergantungan pada sekolah swasta beserta mutu terlapornya (Callista).\n"
                "8. Sekolah negeri terpadat di wilayah prioritas (Callista).\n\n"
                "Pilih pertanyaan di menu kiri untuk melihat tabel hasil."
            )
        live = live_data or self._load_live_data()
        if not live or query_id not in live.get("vital_queries", {}):
            return "Data kueri vital belum bisa dimuat sekarang. Coba buka halaman **Kueri Vital (/kueri)** untuk melihat hasilnya."
        query = live["vital_queries"][query_id]
        rows = query["rows"]
        detail = query.get("detail") or {}
        if detail.get("unavailable") and not rows:
            return (
                f"Untuk **{names[query_id]}**, data pendukung belum tersedia pada dataset aktif. "
                f"{detail.get('insight', '')} Rincian kueri: **/kueri?id={query_id}**."
            )
        region_names = live["levels"]["SMA"]["analysis"]["regions"]
        named_regions = self._find_mentioned_regions(user_message.casefold(), region_names)
        if query_id == 2 and any(word in user_message.casefold() for word in ("tertinggi", "paling tinggi", "terbesar", "paling banyak")):
            rows = sorted(rows, key=lambda row: row.get("murid_per_1000_penduduk", 0), reverse=True)
        if named_regions:
            matched_set = set(named_regions)
            rows = [row for row in rows if row.get("nama_wilayah") in matched_set]
        lowered = user_message.casefold()
        wants_low = any(word in lowered for word in ("terendah", "paling rendah", "terkecil", "paling sedikit"))
        wants_high = any(word in lowered for word in ("tertinggi", "paling tinggi", "terbesar", "paling banyak"))
        if wants_low and query_id in (3, 4, 8):
            requested = "beban guru terendah" if query_id == 3 else "selisih rasio terkecil" if query_id == 4 else "jumlah murid paling sedikit"
            return (
                f"Kueri vital Q{query_id} yang tersedia memang disusun untuk mencari {('10' if query_id != 8 else '20')} hasil **tertinggi** "
                f"({names[query_id]}), jadi tidak cukup data untuk memastikan {requested}. "
                f"Saya tidak akan membalik urutannya dari sebagian hasil saja."
            )
        if wants_low and query_id == 1:
            rows = sorted(rows, key=lambda row: row.get("murid_per_sekolah", float("inf")))
        elif wants_low and query_id == 6:
            rows = sorted(rows, key=lambda row: row.get("murid_mutu_rendah", float("inf")))
        elif wants_low and query_id == 7:
            rows = sorted(rows, key=lambda row: row.get("porsi_murid_swasta_pct", float("inf")))
        elif wants_high and query_id == 2:
            rows = sorted(rows, key=lambda row: row.get("murid_per_1000_penduduk", 0), reverse=True)
        if not rows:
            if named_regions and query_id in (3, 4, 8):
                limit = 20 if query_id == 8 else 10
                return (
                    f"**{named_regions[0]}** tidak termasuk {limit} wilayah/sekolah teratas untuk **{names[query_id]}** "
                    f"pada data aktif. Daftar lengkap tersedia di **/kueri?id={query_id}**."
                )
            return f"Untuk **{names[query_id]}**, belum ada baris hasil pada data aktif. Rincian tersedia di **Kueri Vital (/kueri?id={query_id})**."
        descriptions = {
            1: lambda r: f"{r['nama_wilayah']}: **{self._format_ratio(r.get('murid_per_sekolah'))} murid/sekolah**, selisih {self._format_ratio(r.get('selisih_dari_rerata'))} dari rerata provinsi.",
            2: lambda r: f"{r['nama_wilayah']}: **{self._format_ratio(r.get('murid_per_1000_penduduk'))} murid per 1.000 penduduk** (BPS {r.get('tahun_penduduk', 2026)}).",
            3: lambda r: f"{r['nama_wilayah']}: **{self._format_ratio(r.get('murid_per_guru'))} murid/guru SMA**, acuan {self._format_ratio(r.get('acuan_provinsi'))}; {r.get('kategori_penalaran', 'kategori tidak tersedia')}, dengan {self._format_int(r.get('murid_mutu_rendah', 0))} murid di sekolah mutu rendah.",
            4: lambda r: f"{r['nama_wilayah']}: rasio SMK:SMA **{self._format_ratio(r.get('rasio_smk_per_sma'))}**, rasio provinsi {self._format_ratio(r.get('rasio_provinsi'))}; selisih {self._format_ratio(r.get('selisih_mutlak'))} ({r.get('arah', '—')}), rata-rata bintang SMK {self._format_ratio(r.get('rata_bintang_smk'))}.",
            5: lambda r: f"{r['nama_wilayah']}: **{r.get('kategori', '—')}** — {r.get('alasan', 'indikator tidak tersedia')}.",
            6: lambda r: f"{r['nama_wilayah']}: **{self._format_int(r.get('murid_mutu_rendah', 0))} murid** terdampak ({self._format_ratio(r.get('porsi_murid_mutu_rendah_pct'))}%).",
            7: lambda r: f"{r['nama_wilayah']}: porsi sekolah swasta **{self._format_ratio(r.get('porsi_sekolah_swasta_pct'))}%** dan murid swasta {self._format_ratio(r.get('porsi_murid_swasta_pct'))}%; {self._format_int(r.get('swasta_mutu_rendah', 0))} sekolah swasta bermutu rendah ({self._format_ratio(r.get('porsi_swasta_mutu_rendah_pct'))}%), dengan rata-rata {self._format_ratio(r.get('rata_bintang_swasta'))} bintang.",
            8: lambda r: f"{r['nama_wilayah']} ({r.get('jenjang', '—')}): **{r.get('nama_sekolah', '—')}** — {self._format_int(r.get('murid', r.get('jumlah_murid', 0)))} murid; wilayah berstatus {r.get('kategori_penalaran', r.get('kategori', 'Prioritas tinjauan'))}.",
        }
        count_match = re.search(r"\b(?:top|teratas|sebutkan|tampilkan)\s*(\d{1,2})\b", user_message.casefold())
        limit = min(int(count_match.group(1)), 20) if count_match else 5
        take = rows[:limit] if not named_regions else rows
        lines = [f"Hasil **{names[query_id]}** dari **{query.get('source', 'data aktif')}**:", ""]
        lines.extend(f"{index}. {descriptions[query_id](row)}" for index, row in enumerate(take, start=1))
        if not named_regions and len(rows) > len(take):
            lines.append(f"\nMenampilkan {len(take)} dari {len(rows)} baris. Lihat tabel lengkap di **/kueri?id={query_id}**.")
        return "\n".join(lines)

    @staticmethod
    def _find_mentioned_regions(text_lower: str, region_names: list[str]) -> list[str]:
        """Match full or short kabupaten/kota names in user message."""
        full_matches = []
        for name in region_names:
            lower_name = name.lower()
            variants = [lower_name]
            if lower_name.startswith("kabupaten "):
                variants.append("kab. " + lower_name[len("kabupaten "):])
                variants.append("kab " + lower_name[len("kabupaten "):])
            for variant in variants:
                if re.search(rf"\b{re.escape(variant)}\b", text_lower):
                    if name not in full_matches:
                        full_matches.append(name)
                    break

        if full_matches:
            return full_matches

        short_matches = []
        for name in region_names:
            lower_name = name.lower()
            for prefix in ("kabupaten ", "kota "):
                if lower_name.startswith(prefix):
                    short_name = lower_name[len(prefix):]
                    if re.search(rf"\b{re.escape(short_name)}\b", text_lower):
                        short_matches.append(name)
                    break
        return short_matches

    @staticmethod
    def _format_int(value: float | int) -> str:
        return f"{int(value):,}".replace(",", ".")

    @staticmethod
    def _format_ratio(value: Optional[float]) -> str:
        if value is None:
            return "-"
        return f"{float(value):.1f}".replace(".", ",")

    def _format_region_response(self, live_data: dict, matched_regions: list[str], levels: list[str]) -> str:
        """Give a compact profile only when the user explicitly requests one."""
        lines = []
        for region in matched_regions[:2]:
            for level in levels:
                level_data = live_data["levels"][level]
                classified = level_data["classified"]
                benchmarks = level_data["benchmarks"]
                row_df = classified[classified["nama_wilayah"] == region]
                if row_df.empty:
                    continue
                row = row_df.iloc[0]
                lines.append(
                    f"**{region} · {level}**: {self._format_int(row['jumlah_sekolah_total'])} sekolah, "
                    f"{self._format_int(row['jumlah_murid_total'])} murid, {self._format_int(row['jumlah_guru_total'])} guru; "
                    f"kategori **{row['kategori']}**."
                )
        return "\n".join(lines) if lines else "Profil wilayah itu belum ada di data aktif."

    def _format_region_metric_response(
        self, live_data: dict, matched_regions: list[str], levels: list[str], metric: tuple[str, str]
    ) -> str:
        """Answer only the requested statistic for the named region(s)."""
        column, label = metric
        lines = [f"Ini **{label}** pada data aktif:", ""]
        for region in matched_regions[:3]:
            for level in levels:
                level_data = live_data["levels"][level]
                classified = level_data["classified"]
                row_df = classified[classified["nama_wilayah"] == region]
                if row_df.empty:
                    continue
                row = row_df.iloc[0]
                value = row.get(column)
                formatted = self._format_int(value) if column.startswith("jumlah_") and pd.notna(value) else self._format_ratio(value)
                if column.startswith("jumlah_"):
                    unit = "sekolah" if "sekolah" in column else "guru" if "guru" in column else "murid"
                    line = f"- **{region} · {level}**: **{formatted} {unit}**."
                else:
                    unit = "murid/sekolah" if column == "murid_per_sekolah" else "murid/guru"
                    line = f"- **{region} · {level}**: **{formatted} {unit}**."
                benchmark_column = {"murid_per_sekolah": "murid_per_sekolah", "murid_per_guru": "murid_per_guru"}.get(column)
                if benchmark_column:
                    benchmark = level_data["benchmarks"].get(benchmark_column)
                    if benchmark is not None:
                        delta = float(value) - float(benchmark) if pd.notna(value) else None
                        line += f" Acuan provinsi {self._format_ratio(benchmark)}; selisih {self._format_ratio(delta)}."
                lines.append(line)
        if len(lines) == 2:
            lines.append("Angka untuk wilayah tersebut belum tersedia di data aktif.")
        return "\n".join(lines)

    def _format_region_classification_response(
        self, live_data: dict, matched_regions: list[str], levels: list[str]
    ) -> str:
        """Explain the exact classification and evidence for the named region(s)."""
        lines = ["Ini status wilayah pada data aktif:", ""]
        for region in matched_regions[:3]:
            for level in levels:
                item = live_data["levels"][level]
                rows = item["classified"]
                selected = rows[rows["nama_wilayah"] == region]
                if selected.empty:
                    continue
                row = selected.iloc[0]
                lines.append(
                    f"- **{region} · {level}**: **{row['kategori']}** — {row['alasan']}. "
                    f"Murid/sekolah {self._format_ratio(row['murid_per_sekolah'])} "
                    f"(acuan {self._format_ratio(item['benchmarks']['murid_per_sekolah'])}); "
                    f"murid/guru {self._format_ratio(row['murid_per_guru'])} "
                    f"(acuan {self._format_ratio(item['benchmarks']['murid_per_guru'])})."
                )
        if len(lines) == 2:
            lines.append("Klasifikasi untuk wilayah tersebut belum tersedia di data aktif.")
        return "\n".join(lines)

    def _format_classification_response(
        self, live_data: Optional[dict], levels: list[str], user_message: str = ""
    ) -> str:
        """Answer the requested classification fact, count, or list without mixing them."""
        text = user_message.casefold()
        if "perlu ditinjau" in text:
            category = "Perlu ditinjau"
        elif "pemantauan" in text:
            category = "Pemantauan"
        else:
            category = "Prioritas tinjauan"
        is_count = any(term in text for term in ("berapa", "jumlah", "banyaknya", "ada berapa"))
        asks_list = any(term in text for term in ("wilayah mana", "daerah mana", "sebutkan", "daftar", "wilayah apa")) or "wilayah" in text
        if not live_data:
            return "Data klasifikasi belum bisa dimuat sekarang."

        lines = []
        for level in levels:
            classified = live_data["levels"][level]["classified"]
            selected = classified[classified["kategori"] == category]
            if is_count:
                lines.append(f"**{level} · {category}: {len(selected)} wilayah.**")
            elif asks_list:
                count_match = re.search(r"\b(?:top|teratas|sebutkan|tampilkan)\s*(\d{1,2})\b", text)
                limit = min(int(count_match.group(1)), 20) if count_match else 10
                selected = selected.sort_values("murid_per_sekolah", ascending=False)
                total = len(selected)
                names = ", ".join(selected.head(limit)["nama_wilayah"].astype(str).tolist())
                suffix = f"; menampilkan {min(limit, total)} dari {total}" if total > limit else ""
                lines.append(f"**{level} · {category}**: {names or 'tidak ada'}{suffix}.")
            else:
                if category == "Prioritas tinjauan":
                    rule = "murid/sekolah dan murid/guru sama-sama di atas acuan provinsi tertimbang"
                elif category == "Perlu ditinjau":
                    rule = "tepat satu dari dua rasio (murid/sekolah atau murid/guru) di atas acuan provinsi"
                else:
                    rule = "kedua rasio tidak melampaui acuan provinsi"
                lines.append(f"**{category}** berarti {rule}. Untuk {level}, ada **{len(selected)} wilayah** pada data aktif.")
        return "\n".join(lines)

    def _format_formula_response(
        self, live_data: Optional[dict], levels: list[str], user_message: str = ""
    ) -> str:
        """Explain only the calculation named in the question."""
        text = user_message.casefold()
        if any(term in text for term in ("guru", "beban guru")):
            metric, formula = "murid per guru", "jumlah murid total ÷ jumlah guru total"
        elif any(term in text for term in ("penduduk", "1.000", "1000")):
            metric, formula = "murid per 1.000 penduduk", "(jumlah murid SMA + jumlah murid SMK) ÷ jumlah penduduk BPS × 1.000"
        elif "sekolah" in text:
            metric, formula = "murid per sekolah", "jumlah murid total ÷ jumlah sekolah total"
        else:
            metric, formula = "pembanding provinsi tertimbang", "total murid seluruh wilayah ÷ total sekolah (atau total guru) seluruh Jawa Timur"
        result = f"**Rumus {metric}:** {formula}."
        if live_data and metric in ("murid per guru", "murid per sekolah"):
            for level in levels:
                benchmark = live_data["levels"][level]["benchmarks"].get(metric.replace(" ", "_"))
                if benchmark is not None:
                    result += f" Acuan {level} saat ini: **{self._format_ratio(benchmark)}**."
        return result

    def _format_ranking_response(self, live_data: dict, text_lower: str, levels: list[str]) -> str:
        """Return only the requested ranking metric, direction, and number of rows."""
        ascending = any(kw in text_lower for kw in ("terendah", "paling rendah", "terkecil", "paling kecil", "tersedikit"))
        direction_label = "paling rendah" if ascending else "paling tinggi"
        count_match = re.search(r"\b(?:top|teratas|sebutkan|tampilkan)\s*(\d{1,2})\b", text_lower)
        limit = min(int(count_match.group(1)), 20) if count_match else 5

        if any(term in text_lower for term in ("per 1.000", "per 1000", "penduduk")):
            vital = live_data["vital_queries"].get(2, {})
            rows = vital.get("rows", [])
            ascending = not any(kw in text_lower for kw in ("tertinggi", "paling tinggi", "terbesar", "paling banyak"))
            if not ascending:
                rows = sorted(rows, key=lambda row: row.get("murid_per_1000_penduduk", 0), reverse=True)
            metric = "murid_per_1000_penduduk"
            metric_label = "murid per 1.000 penduduk"
            direction_label = "paling rendah" if ascending else "paling tinggi"
            lines = [f"**{limit} wilayah {metric_label} {direction_label}:**"]
            for idx, row in enumerate(rows[:limit], start=1):
                lines.append(f"{idx}. {row.get('nama_wilayah')}: **{self._format_ratio(row.get(metric))}**")
            lines.append("Sumber penduduk: BPS 2026. Rincian: **/kueri?id=2**.")
            return "\n".join(lines)
        if "sekolah" in text_lower and any(word in text_lower for word in ("jumlah", "banyak", "terbanyak", "tertinggi", "terendah")):
            metric = "jumlah_sekolah_total"
            metric_label = "jumlah sekolah"
        elif "guru" in text_lower and any(word in text_lower for word in ("murid", "rasio", "per guru", "beban")):
            metric = "murid_per_guru"
            metric_label = "rasio murid per guru"
        elif "guru" in text_lower:
            metric = "jumlah_guru_total"
            metric_label = "jumlah guru"
        elif "murid" in text_lower and "per" not in text_lower and "rasio" not in text_lower and "sekolah" not in text_lower:
            metric = "jumlah_murid_total"
            metric_label = "jumlah murid"
        else:
            metric = "murid_per_sekolah"
            metric_label = "rasio murid per sekolah"

        lines = [f"Oke, sudah saya urutin! Ini 5 wilayah dengan **{metric_label} {direction_label}** di Jawa Timur:", ""]
        for level in levels:
            level_data = live_data["levels"][level]
            classified = level_data["classified"]
            benchmarks = level_data["benchmarks"]
            valid = classified[classified[metric].notna()].sort_values(metric, ascending=ascending).head(limit)

            bench_text = ""
            if metric in benchmarks:
                bench_text = f" (acuan provinsinya {self._format_ratio(benchmarks[metric])})"
            lines.append(f"**{limit} wilayah {metric_label} {direction_label} · {level}**{bench_text}:")
            for idx, (_, row) in enumerate(valid.iterrows(), start=1):
                if metric == "jumlah_murid_total":
                    val = self._format_int(row[metric]) + " murid"
                elif metric == "jumlah_sekolah_total":
                    val = self._format_int(row[metric]) + " sekolah"
                elif metric == "jumlah_guru_total":
                    val = self._format_int(row[metric]) + " guru"
                else:
                    val = self._format_ratio(row[metric])
                lines.append(f"{idx}. {row['nama_wilayah']}: **{val}**")
            lines.append("")
        return "\n".join(lines).strip()

    def _chat_builtin(self, user_message: str, conversation_history: Optional[list] = None) -> dict:
        """Built-in zero-config assistant backed by EduGraph Jatim live data."""
        text = user_message.lower().strip()
        live_data = self._load_live_data()
        if live_data:
            region_names = live_data["levels"]["SMA"]["analysis"]["regions"]
            user_message = self._resolve_followup_message(user_message, conversation_history, region_names)
            text = user_message.casefold().strip()
        has_sma = bool(re.search(r"\bsma\b", text))
        has_smk = bool(re.search(r"\bsmk\b", text))
        levels = ["SMA"] if has_sma and not has_smk else (["SMK"] if has_smk and not has_sma else ["SMA", "SMK"])

        if live_data:
            region_names = live_data["levels"]["SMA"]["analysis"]["regions"]
            matched_regions = self._find_mentioned_regions(text, region_names)
            if any(term in text for term in ("smn", "sman", "smks", "smkn", "npsn")) or re.search(r"\b\d{8}\b", text):
                school_answer = self._format_named_school_response(user_message)
                if school_answer:
                    return {"response": school_answer, "error": None}
            if self._is_school_ranking_request(text):
                count_match = re.search(r"\b(?:top|teratas|sebutkan|tampilkan)\s*(\d{1,2})\b", text)
                limit = min(int(count_match.group(1)), 10) if count_match else 1
                return {
                    "response": self._format_school_ranking_response(user_message, matched_regions, levels, limit),
                    "error": None,
                }
            if self._is_school_list_request(text):
                return {
                    "response": self._format_school_list_response(user_message, matched_regions, levels),
                    "error": None,
                }
            if matched_regions:
                metric = self._detect_region_metric(text)
                comparison_words = ("paling", "tertinggi", "terendah", "peringkat", "ranking", "dibanding", "acuan", "provinsi", "beda", "berbeda")
                asks_single_value = any(word in text for word in ("berapa", "jumlah", "total", "nilai", "banyak"))
                vital_id = self._detect_vital_query(text)
                if metric and asks_single_value and not any(word in text for word in comparison_words):
                    return {
                        "response": self._format_region_metric_response(live_data, matched_regions, levels, metric),
                        "error": None,
                    }
                if vital_id is not None:
                    return {"response": self._answer_vital_query(user_message, vital_id, live_data), "error": None}
                if any(kw in text for kw in ("prioritas", "ditinjau", "pemantauan", "klasifikasi", "kategori", "penalaran")):
                    return {
                        "response": self._format_region_classification_response(live_data, matched_regions, levels),
                        "error": None,
                    }
                if any(kw in text for kw in ("profil", "ringkasan", "gambaran")):
                    return {"response": self._format_region_response(live_data, matched_regions, levels), "error": None}
                region_text = " atau ".join(matched_regions[:2])
                return {
                    "response": (
                        f"Detail **{region_text}** yang dicari belum jelas. Pilih satu: jumlah murid, sekolah, guru, "
                        "rasio murid/sekolah, rasio murid/guru, atau status Prioritas tinjauan."
                    ),
                    "error": None,
                }

        # Pertanyaan rumus dijawab dengan rumus, bukan tabel kueri vital yang kata kuncinya mirip.
        if any(kw in text for kw in ("rumus", "formula", "perhitungan", "menghitung")):
            return {"response": self._format_formula_response(live_data, levels, user_message), "error": None}

        vital_id = self._detect_vital_query(text)
        if vital_id is not None:
            return {"response": self._answer_vital_query(user_message, vital_id, live_data), "error": None}

        if any(kw in text for kw in ("prioritas", "ditinjau", "pemantauan", "klasifikasi", "kategori", "penalaran")):
            return {"response": self._format_classification_response(live_data, levels, user_message), "error": None}

        if any(kw in text for kw in ("rumus", "metode", "perhitungan", "menghitung", "formula", "pembanding", "acuan", "tertimbang")):
            return {"response": self._format_formula_response(live_data, levels, user_message), "error": None}

        if live_data and any(kw in text for kw in ("tertinggi", "terbanyak", "terbesar", "terendah", "paling", "ranking", "peringkat", "rasio")):
            return {"response": self._format_ranking_response(live_data, text, levels), "error": None}

        if any(kw in text for kw in ("export", "ekspor", "csv", "geojson", "download", "unduh")):
            if "geojson" in text:
                detail = "Pilih GeoJSON untuk mengunduh titik sekolah beserta geometri koordinatnya."
            elif "csv" in text:
                detail = "Pilih CSV untuk mengunduh tabel sekolah yang mengikuti filter jenjang, status, wilayah, dan pencarian."
            else:
                detail = "Di halaman Peta, terapkan filter yang diinginkan lalu pilih Export dan format CSV atau GeoJSON."
            return {
                "response": f"{detail} Halaman: **/peta**.",
                "error": None,
            }

        if any(kw in text for kw in ("peta", "map", "leaflet", "titik", "lokasi", "cluster", "zoom")):
            return {
                "response": (
                    "Di **Peta Interaktif (/peta)**, pilih jenjang, status, atau kabupaten/kota untuk menyaring titik sekolah. "
                    "Pilih satu titik untuk melihat nama sekolah, NPSN, jumlah murid, dan catatan mutu."
                ),
                "error": None,
            }

        if any(kw in text for kw in ("kueri", "query", "cypher", "neo4j", "skema", "graph", "vital")):
            return {
                "response": (
                    "Kalau mau analisis cepat tanpa filter manual satu-satu, coba buka halaman **Kueri Vital (/kueri)** deh. "
                    "Di situ ada delapan analisis: murid per sekolah vs rerata, murid per 1.000 penduduk, beban guru SMA dengan konteks prioritas dan mutu, rasio SMK:SMA, prioritas tinjauan, mutu rendah, ketergantungan sekolah swasta, dan sekolah negeri terpadat di wilayah prioritas. Hasilnya ditampilkan sebagai tabel.\n\n"
                    "Sementara di halaman **Skema (/skema)**, kamu bisa lihat susunan node dan relasi Knowledge Graph-nya. "
                    "Kalaupun Neo4j lagi nggak tersambung, sistemnya otomatis jalan pakai agregasi Pandas lokal jadi hasilnya tetap keluar lengkap.\n\n"
                    f"{self.DISCLAIMER}\n\n"
                    "Kira-kira lagi pengen lihat hasil kueri yang mana?"
                ),
                "error": None,
            }

        if any(kw in text for kw in ("dashboard", "cara", "pakai", "gunakan", "fitur", "panduan", "bantuan", "tentang", "edugraph", "sumber", "dataset")):
            if "dashboard" in text:
                return {"response": "**Dashboard (/dashboard)** menampilkan ringkasan indikator, perbandingan SMA/SMK, dan klasifikasi per kabupaten/kota.", "error": None}
            if "sumber" in text or "dataset" in text:
                return {"response": "Data profil murid/guru berasal dari Data Induk PTK; data sekolah, status, lokasi, dan mutu berasal dari snapshot GeoPortal. Kueri vital memakai Neo4j saat tersambung.", "error": None}
            if "skema" in text or "graph" in text or "neo4j" in text:
                state = "tersambung" if live_data and live_data["vital_queries"].get(1, {}).get("source") == "Neo4j" else "tidak tersambung; mode lokal aktif"
                return {"response": f"Neo4j saat ini **{state}**. Struktur graph dapat dilihat di **/skema**.", "error": None}
            if "fitur" in text or "edugraph" in text or "tentang" in text:
                return {"response": "EduGraph Jatim menyediakan Dashboard (/dashboard), Peta Interaktif (/peta), Kueri Vital (/kueri), dan Policy Brief (/laporan) untuk data SMA/SMK di Jawa Timur.", "error": None}
            return {
                "response": (
                    "Sebutkan menu atau data yang ingin dibantu: Dashboard, Peta, Kueri Vital, Policy Brief, atau ekspor."
                ),
                "error": None,
            }

        if any(kw in text for kw in ("terima kasih", "makasih", "thanks", "thank you", "thx")):
            return {
                "response": (
                    "Sama-sama! Senang banget bisa bantu. Kalau nanti ada kabupaten/kota lain yang mau dicek "
                    "atau ada hal lain di EduGraph Jatim yang bikin penasaran, langsung chat saya aja ya!"
                ),
                "error": None,
            }

        if re.search(r"^(halo+|hai+|hi+|hello+|hey+|permisi|assalamualaikum|selamat\s+(pagi|siang|sore|malam))\b", text):
            return {
                "response": (
                    "Halo! Tulis data yang ingin dicari, misalnya jumlah murid SMA di Surabaya atau sekolah SMK dengan murid terbanyak di Mojokerto."
                ),
                "error": None,
            }

        return {
            "response": (
                "Saya belum menemukan metrik yang dimaksud. Sebutkan satu hal yang ingin dicari—misalnya jumlah murid, jumlah sekolah, rasio murid/guru, status prioritas, atau nama sekolah—dan wilayah/jenjangnya."
            ),
            "error": None,
        }

    def check_connection(self) -> bool:
        """Check if active AI backend is available."""
        if self.provider == "gemini":
            return bool(self.gemini_api_key and len(self.gemini_api_key.strip()) > 10)
        if self.provider == "groq":
            return bool(self.groq_api_key and len(self.groq_api_key.strip()) > 10)
        if self.provider == "builtin":
            return True
        models = self._probe_ollama_models(timeout=2.0)
        if models is None:
            return False
        return any("qwen" in model.get("name", "").lower() for model in models)

    def get_provider_info(self) -> dict:
        """Get information about current provider."""
        return {
            "provider": self.provider,
            "model": self.model,
            "available": self.check_connection(),
        }
