/* Sertifikatni yuklab oliş: SVG → PNG (canvas) yoki PDF (JPEG rasmli bir sahifali A4, kutubxonasiz). */
(() => {
  "use strict";

  const SCALE = 2;                 // 1123×794 → 2246×1588 piksel (çop etiş uçun yetarli)
  const PAGE = [841.89, 595.28];   // A4 albom (pt)

  async function render(imageUrl) {
    const response = await fetch(imageUrl, { credentials: "same-origin" });
    if (!response.ok) throw new Error("svg");
    const svg = await response.text();
    const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
    try {
      const image = new Image();
      image.decoding = "sync";
      await new Promise((resolve, reject) => {
        image.onload = resolve;
        image.onerror = reject;
        image.src = url;
      });
      const width = image.naturalWidth || 1123;
      const height = image.naturalHeight || 794;
      const canvas = document.createElement("canvas");
      canvas.width = width * SCALE;
      canvas.height = height * SCALE;
      const context = canvas.getContext("2d");
      context.fillStyle = "#ffffff";
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      return canvas;
    } finally {
      URL.revokeObjectURL(url);
    }
  }

  function save(blob, filename) {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 4000);
  }

  function pdfFromJpeg(jpeg, width, height) {
    const encoder = new TextEncoder();
    const parts = [];
    const offsets = [];
    let length = 0;
    const push = (chunk) => {
      const bytes = typeof chunk === "string" ? encoder.encode(chunk) : chunk;
      parts.push(bytes);
      length += bytes.length;
    };
    const object = (number, body) => {
      offsets[number] = length;
      push(`${number} 0 obj\n`);
      body();
      push("\nendobj\n");
    };
    const [pageWidth, pageHeight] = PAGE;
    const content = `q ${pageWidth} 0 0 ${pageHeight} 0 0 cm /Im0 Do Q`;
    push("%PDF-1.4\n%âãÏÓ\n");
    object(1, () => push("<< /Type /Catalog /Pages 2 0 R >>"));
    object(2, () => push("<< /Type /Pages /Kids [3 0 R] /Count 1 >>"));
    object(3, () => push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pageWidth} ${pageHeight}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>`));
    object(4, () => {
      push(`<< /Type /XObject /Subtype /Image /Width ${width} /Height ${height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>\nstream\n`);
      push(jpeg);
      push("\nendstream");
    });
    object(5, () => push(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`));
    const xref = length;
    let table = "xref\n0 6\n0000000000 65535 f \n";
    for (let number = 1; number <= 5; number += 1) table += `${String(offsets[number]).padStart(10, "0")} 00000 n \n`;
    push(`${table}trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
    return new Blob(parts, { type: "application/pdf" });
  }

  async function download(imageUrl, id, kind) {
    const canvas = await render(imageUrl);
    if (kind === "png") {
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
      save(blob, `${id}.png`);
      return;
    }
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.92));
    const jpeg = new Uint8Array(await blob.arrayBuffer());
    save(pdfFromJpeg(jpeg, canvas.width, canvas.height), `${id}.pdf`);
  }

  function bind(scope) {
    const figure = scope.querySelector("[data-cert]");
    if (!figure) return;
    scope.querySelectorAll("[data-cert-download]").forEach((button) => {
      button.addEventListener("click", async () => {
        const label = button.textContent;
        button.disabled = true;
        button.textContent = "⏳";
        try {
          await download(figure.dataset.certImage, figure.dataset.certId, button.dataset.certDownload);
        } catch {
          window.open(figure.dataset.certImage, "_blank", "noopener");
        } finally {
          button.disabled = false;
          button.textContent = label;
        }
      });
    });
  }

  window.YDCert = { bind, download };
  const page = document.querySelector("main");
  if (page && page.querySelector("[data-cert]") && !page.querySelector("[data-exam]")) bind(page);
})();
