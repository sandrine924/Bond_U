import base64
import io
from django.urls import reverse
import qrcode


def verify_qr_data_uri(request, public_id):
    """
    Returns a data: URI for a PNG QR pointing at the public verification URL.
    Uses request.build_absolute_uri so the printed URL matches the host the
    learner is using (localhost in dev, real domain in pilot).
    """
    path = reverse("verify_certificate", args=[public_id])
    url = request.build_absolute_uri(path)

    img = qrcode.make(url, box_size=6, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}", url