import streamlit as st
import yt_dlp
import tempfile
import os
import shutil

st.set_page_config(page_title="دانلود ویدیوی یوتیوب", page_icon="📥", layout="centered")

# --- استایل راست‌چین برای فارسی ---
st.markdown("""
<style>
    .stApp { direction: rtl; text-align: right; }
    .stTextInput > div > div > input { direction: ltr; text-align: left; }
    div[data-testid="stForm"] { direction: rtl; }
</style>
""", unsafe_allow_html=True)

st.title("📥 دانلود ویدیوی یوتیوب")
st.caption("لینک ویدیو رو پیست کن، فرمت رو انتخاب کن و دانلود بزن")

url = st.text_input("لینک یوتیوب", placeholder="https://www.youtube.com/watch?v=...")
fmt = st.radio("فرمت خروجی", ["ویدیو (mp4)", "فقط صدا (mp3)"], horizontal=True)

download_clicked = st.button("🎬 آماده‌سازی دانلود", type="primary", use_container_width=True)

if download_clicked:
    if not url.strip():
        st.error("لطفاً یک لینک یوتیوب وارد کنید")
    elif not ("youtube.com" in url or "youtu.be" in url):
        st.error("لینک وارد شده معتبر به نظر نمی‌رسد")
    else:
        tmp_dir = tempfile.mkdtemp()
        try:
            with st.spinner("در حال دانلود از یوتیوب... ممکنه چند ثانیه طول بکشه"):
                ydl_opts = {
                    "outtmpl": os.path.join(tmp_dir, "%(title).100s.%(ext)s"),
                    "noplaylist": True,
                    "quiet": True,
                    "no_warnings": True,
                    # روی هاست‌های ابری، یوتیوب کلاینت وب رو بیشتر مسدود می‌کنه؛
                    # کلاینت‌های اندروید/آی‌او‌اس معمولاً محدودیت کمتری دارن
                    "extractor_args": {
                        "youtube": {
                            "player_client": ["android", "ios", "web"],
                        }
                    },
                    "http_headers": {
                        "User-Agent": "com.google.android.youtube/19.09.37 (Linux; U; Android 14) gzip",
                    },
                }

                if fmt == "فقط صدا (mp3)":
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
                    if fmt == "فقط صدا (mp3)":
                        filename = os.path.splitext(filename)[0] + ".mp3"

            if os.path.exists(filename):
                with open(filename, "rb") as f:
                    file_bytes = f.read()

                st.success(f"✅ آماده شد: {os.path.basename(filename)}")
                st.download_button(
                    label="⬇️ دانلود فایل",
                    data=file_bytes,
                    file_name=os.path.basename(filename),
                    mime="video/mp4" if fmt == "ویدیو (mp4)" else "audio/mpeg",
                    use_container_width=True,
                )
            else:
                st.error("فایل دانلود شده پیدا نشد")

        except yt_dlp.utils.DownloadError as e:
            st.error(f"دانلود ناموفق بود: {e}")
        except Exception as e:
            st.error(f"خطا: {e}")
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

st.divider()
st.caption(
    "⚠️ این ابزار فقط برای استفادهٔ شخصی/آموزشی مناسبه. دانلود محتوای دارای کپی‌رایت "
    "ممکنه با قوانین استفادهٔ یوتیوب در تضاد باشه."
)
