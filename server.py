"""
سرور آنلاین دانلود ویدیوی یوتیوب
------------------------------------
این فایل رو روی Render.com (یا سرویس مشابه) دیپلوی می‌کنید.
سرور ویدیو رو موقتاً دانلود می‌کنه، مستقیم به مرورگر کاربر می‌فرسته و پاک می‌کنه.
"""

import os
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()
    fmt = data.get("format", "video")

    if not url:
        return jsonify({"error": "لینک ارسال نشده"}), 400
    if not ("youtube.com" in url or "youtu.be" in url):
        return jsonify({"error": "لینک یوتیوب معتبر نیست"}), 400

    tmp_dir = tempfile.mkdtemp()
    try:
        ydl_opts = {
            "outtmpl": os.path.join(tmp_dir, "%(title).100s.%(ext)s"),
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
        }

        if fmt == "audio":
            ydl_opts.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
        else:
            ydl_opts.update({
                "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "merge_output_format": "mp4",
            })

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if fmt == "audio":
                filename = os.path.splitext(filename)[0] + ".mp3"

        if not os.path.exists(filename):
            return jsonify({"error": "فایل دانلود شده پیدا نشد"}), 500

        response = send_file(
            filename,
            as_attachment=True,
            download_name=os.path.basename(filename),
        )
        response.call_on_close(lambda: shutil.rmtree(tmp_dir, ignore_errors=True))
        return response

    except yt_dlp.utils.DownloadError as e:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return jsonify({"error": "دانلود ناموفق بود: " + str(e)}), 502
    except Exception as e:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
