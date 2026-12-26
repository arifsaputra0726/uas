from abc import ABC, abstractmethod
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sqlite3
from urllib.parse import parse_qs, urlparse


class BaseEntity(ABC):
    @property
    @abstractmethod
    def id(self):
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        pass

    @abstractmethod
    def validate(self) -> None:
        pass


class Buku(BaseEntity):
    def __init__(
        self,
        judul: str,
        penulis: str,
        tahun: int,
        stok: int,
        buku_id: int | None = None,
    ):
        self.__id = buku_id
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self.stok = stok

    @property
    def id(self) -> int | None:
        return self.__id

    @id.setter
    def id(self, value: int | None) -> None:
        self.__id = value

    @property
    def judul(self) -> str:
        return self.__judul

    @judul.setter
    def judul(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Judul buku wajib diisi dan berupa teks.")
        self.__judul = value.strip()

    @property
    def penulis(self) -> str:
        return self.__penulis

    @penulis.setter
    def penulis(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Nama penulis wajib diisi dan berupa teks.")
        self.__penulis = value.strip()

    @property
    def tahun(self) -> int:
        return self.__tahun

    @tahun.setter
    def tahun(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 1000 or value > 2100:
            raise ValueError("Tahun terbit harus berupa angka antara 1000 hingga 2100.")
        self.__tahun = value

    @property
    def stok(self) -> int:
        return self.__stok

    @stok.setter
    def stok(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Stok harus berupa angka bulat minimal 0.")
        self.__stok = value

    def validate(self) -> None:
        self.judul = self.__judul
        self.penulis = self.__penulis
        self.tahun = self.__tahun
        self.stok = self.__stok

    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "judul": self.__judul,
            "penulis": self.__penulis,
            "tahun": self.__tahun,
            "stok": self.__stok,
        }

    @classmethod
    def from_dict(cls, data: dict, buku_id: int | None = None) -> "Buku":
        if not isinstance(data, dict):
            raise ValueError("Body JSON harus berupa objek.")
        required_fields = ("judul", "penulis", "tahun", "stok")
        missing = [field for field in required_fields if field not in data]
        if missing:
            raise ValueError(f"Field wajib tidak lengkap: {', '.join(missing)}.")
        return cls(
            judul=data["judul"],
            penulis=data["penulis"],
            tahun=data["tahun"],
            stok=data["stok"],
            buku_id=buku_id,
        )


class BaseRepository(ABC):
    @abstractmethod
    def get_all(self, search: str | None = None) -> list:
        pass

    @abstractmethod
    def get_by_id(self, item_id: int):
        pass

    @abstractmethod
    def create(self, item):
        pass

    @abstractmethod
    def update(self, item_id: int, item):
        pass

    @abstractmethod
    def delete(self, item_id: int) -> bool:
        pass


class BukuRepository(BaseRepository):
    def __init__(self, db_path: str = "perpustakaan.db"):
        self._db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS buku (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    judul TEXT NOT NULL,
                    penulis TEXT NOT NULL,
                    tahun INTEGER NOT NULL,
                    stok INTEGER NOT NULL
                )
                """
            )
            count = conn.execute("SELECT COUNT(*) FROM buku").fetchone()[0]
            if count == 0:
                conn.executemany(
                    "INSERT INTO buku (judul, penulis, tahun, stok) VALUES (?, ?, ?, ?)",
                    [
                        ("Pemrograman Berorientasi Objek dengan Python", "Budi Raharjo", 2024, 10),
                        ("Arsitektur REST API Modern", "Eko Kurniawan", 2025, 7),
                    ],
                )

    def _row_to_entity(self, row: sqlite3.Row) -> Buku:
        return Buku(
            buku_id=row["id"],
            judul=row["judul"],
            penulis=row["penulis"],
            tahun=row["tahun"],
            stok=row["stok"],
        )

    def get_all(self, search: str | None = None) -> list[Buku]:
        with self._connect() as conn:
            if search:
                keyword = f"%{search.strip()}%"
                rows = conn.execute(
                    "SELECT * FROM buku WHERE judul LIKE ? OR penulis LIKE ? ORDER BY id ASC",
                    (keyword, keyword),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM buku ORDER BY id ASC").fetchall()
        return [self._row_to_entity(row) for row in rows]

    def get_by_id(self, item_id: int) -> Buku | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM buku WHERE id = ?", (item_id,)).fetchone()
        return self._row_to_entity(row) if row else None

    def create(self, item: Buku) -> Buku:
        item.validate()
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO buku (judul, penulis, tahun, stok) VALUES (?, ?, ?, ?)",
                (item.judul, item.penulis, item.tahun, item.stok),
            )
            item.id = cursor.lastrowid
        return item

    def update(self, item_id: int, item: Buku) -> Buku | None:
        item.validate()
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE buku SET judul = ?, penulis = ?, tahun = ?, stok = ? WHERE id = ?",
                (item.judul, item.penulis, item.tahun, item.stok, item_id),
            )
            if cursor.rowcount == 0:
                return None
        item.id = item_id
        return item

    def delete(self, item_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM buku WHERE id = ?", (item_id,))
        return cursor.rowcount > 0


class BaseAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            raise ValueError("Request body tidak boleh kosong.")
        raw_body = self.rfile.read(content_length).decode("utf-8")
        try:
            return json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise ValueError("Format JSON tidak valid.") from exc

    def do_OPTIONS(self) -> None:
        self._send_json(200, {"status": "ok"})


class BukuAPIHandler(BaseAPIHandler):
    repository: BukuRepository | None = None

    def _parse_endpoint(self) -> tuple[str, int | None, dict]:
        parsed = urlparse(self.path)
        clean_path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)
        parts = [part for part in clean_path.split("/") if part]

        if clean_path == "/":
            return "root", None, query
        if parts == ["api", "buku"]:
            return "collection", None, query
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "buku":
            try:
                return "item", int(parts[2]), query
            except ValueError:
                return "invalid_id", None, query
        return "not_found", None, query

    def do_GET(self) -> None:
        route, item_id, query = self._parse_endpoint()
        if route == "root":
            self._send_json(
                200,
                {
                    "message": "REST API CRUD Manajemen Buku (Python OOP)",
                    "endpoints": {
                        "GET /api/buku": "Ambil semua data buku (opsional: ?q=kata_kunci)",
                        "GET /api/buku/{id}": "Ambil detail buku berdasarkan ID",
                        "POST /api/buku": "Tambah data buku baru",
                        "PUT /api/buku/{id}": "Perbarui data buku berdasarkan ID",
                        "DELETE /api/buku/{id}": "Hapus data buku berdasarkan ID",
                    },
                },
            )
            return

        if route == "collection":
            search = query.get("q", [None])[0]
            data = [buku.to_dict() for buku in self.repository.get_all(search=search)]
            self._send_json(200, {"status": "success", "total": len(data), "data": data})
            return

        if route == "item":
            buku = self.repository.get_by_id(item_id)
            if not buku:
                self._send_json(404, {"status": "error", "message": f"Buku dengan ID {item_id} tidak ditemukan."})
                return
            self._send_json(200, {"status": "success", "data": buku.to_dict()})
            return

        if route == "invalid_id":
            self._send_json(400, {"status": "error", "message": "ID buku harus berupa angka."})
            return

        self._send_json(404, {"status": "error", "message": "Endpoint tidak ditemukan."})

    def do_POST(self) -> None:
        route, _, _ = self._parse_endpoint()
        if route != "collection":
            self._send_json(404, {"status": "error", "message": "Endpoint tidak ditemukan."})
            return

        try:
            payload = self._read_json_body()
            buku = Buku.from_dict(payload)
            created = self.repository.create(buku)
            self._send_json(
                201,
                {
                    "status": "success",
                    "message": "Data buku berhasil ditambahkan.",
                    "data": created.to_dict(),
                },
            )
        except ValueError as err:
            self._send_json(400, {"status": "error", "message": str(err)})

    def do_PUT(self) -> None:
        route, item_id, _ = self._parse_endpoint()
        if route == "invalid_id":
            self._send_json(400, {"status": "error", "message": "ID buku harus berupa angka."})
            return
        if route != "item":
            self._send_json(404, {"status": "error", "message": "Endpoint tidak ditemukan."})
            return

        try:
            payload = self._read_json_body()
            buku = Buku.from_dict(payload, buku_id=item_id)
            updated = self.repository.update(item_id, buku)
            if not updated:
                self._send_json(404, {"status": "error", "message": f"Buku dengan ID {item_id} tidak ditemukan."})
                return
            self._send_json(
                200,
                {
                    "status": "success",
                    "message": "Data buku berhasil diperbarui.",
                    "data": updated.to_dict(),
                },
            )
        except ValueError as err:
            self._send_json(400, {"status": "error", "message": str(err)})

    def do_DELETE(self) -> None:
        route, item_id, _ = self._parse_endpoint()
        if route == "invalid_id":
            self._send_json(400, {"status": "error", "message": "ID buku harus berupa angka."})
            return
        if route != "item":
            self._send_json(404, {"status": "error", "message": "Endpoint tidak ditemukan."})
            return

        deleted = self.repository.delete(item_id)
        if not deleted:
            self._send_json(404, {"status": "error", "message": f"Buku dengan ID {item_id} tidak ditemukan."})
            return
        self._send_json(200, {"status": "success", "message": f"Buku dengan ID {item_id} berhasil dihapus."})


class RestAPIServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 8000, db_path: str = "perpustakaan.db"):
        self._host = host
        self._port = port
        self._repository = BukuRepository(db_path=db_path)
        BukuAPIHandler.repository = self._repository
        self._server = HTTPServer((self._host, self._port), BukuAPIHandler)

    def start(self) -> None:
        print(f"Server REST API berjalan di http://{self._host}:{self._port}")
        try:
            self._server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer dihentikan.")
        finally:
            self._server.server_close()


if __name__ == "__main__":
    app = RestAPIServer(host="127.0.0.1", port=8000)
    app.start()