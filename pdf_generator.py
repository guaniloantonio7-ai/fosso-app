import os
import gc
from datetime import datetime
from fpdf import FPDF
from PIL import Image

def _limpiar_texto(texto):
    if texto is None:
        return ""
    return str(texto).encode("latin-1", "replace").decode("latin-1")

def _preparar_miniatura_pdf(ruta_img):
    """Genera una versión ultracompacta temporal para incrustar en PDF sin agotar memoria."""
    if not ruta_img or not os.path.exists(ruta_img):
        return None
    try:
        os.makedirs("data", exist_ok=True)
        temp_path = os.path.join("data", f"tmp_pdf_{os.urandom(5).hex()}.jpg")
        with Image.open(ruta_img) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.thumbnail((480, 480), Image.Resampling.LANCZOS)
            img.save(temp_path, format="JPEG", quality=62, optimize=True)
        return temp_path
    except Exception:
        return None

class ReporteFOSSO(FPDF):
    def __init__(self, titulo_reporte, subtitulo):
        super().__init__()
        self.titulo_reporte = _limpiar_texto(titulo_reporte)
        self.subtitulo = _limpiar_texto(subtitulo)
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        logo = os.path.join("assets", "logo_fosso.png")
        if not os.path.exists(logo):
            logo = os.path.join("assets", "icono_app.png")
        if os.path.exists(logo):
            try:
                self.image(logo, 10, 8, 28)
            except Exception:
                pass
        self.set_font("Arial", "B", 13)
        self.set_text_color(27, 77, 46)
        self.cell(0, 7, self.titulo_reporte, border=0, ln=1, align="R")
        self.set_font("Arial", "", 9)
        self.set_text_color(80, 80, 80)
        self.cell(0, 5, self.subtitulo, border=0, ln=1, align="R")
        self.cell(0, 5, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", border=0, ln=1, align="R")
        self.ln(4)
        self.set_draw_color(27, 77, 46)
        self.set_line_width(0.6)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-13)
        self.set_font("Arial", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"FOSSO - Sistema de Gestion Operativa | Pagina {self.page_no()}", align="C")

def generar_pdf_calidad(registros, nota_gerencia, ruta_salida):
    pdf = ReporteFOSSO("REPORTE DE CALIDAD & 5S", f"Total de registros: {len(registros)}")
    pdf.add_page()
    temporales = []

    if nota_gerencia:
        pdf.set_fill_color(232, 245, 233)
        pdf.set_font("Arial", "B", 9)
        pdf.set_text_color(27, 77, 46)
        pdf.multi_cell(0, 6, _limpiar_texto(f"DIRECTIVA GERENCIAL: {nota_gerencia}"), border=1, fill=True)
        pdf.ln(4)

    for r in registros:
        if pdf.get_y() > 215:
            pdf.add_page()

        pdf.set_fill_color(240, 244, 241)
        pdf.set_font("Arial", "B", 10)
        pdf.set_text_color(20, 20, 20)
        encabezado = f"Item #{r.get('item', '')} | Estado: {r.get('estado', '')} | Fecha Hallazgo: {r.get('fecha_hallazgo', '')} | Levantamiento: {r.get('fecha_levantamiento') or 'Pendiente'}"
        pdf.cell(0, 7, _limpiar_texto(encabezado), border=1, ln=1, fill=True)

        y_inicio = pdf.get_y() + 2
        pdf.set_font("Arial", "B", 9)
        pdf.set_text_color(192, 57, 43)
        pdf.set_xy(10, y_inicio)
        pdf.cell(92, 5, "1. HALLAZGO / OBSERVACION:", ln=1)
        pdf.set_font("Arial", "", 8.5)
        pdf.set_text_color(30, 30, 30)
        pdf.set_x(10)
        pdf.multi_cell(92, 4.5, _limpiar_texto(r.get("hallazgo", "")))
        y_txt_izq = pdf.get_y()

        pdf.set_font("Arial", "B", 9)
        pdf.set_text_color(39, 174, 96)
        pdf.set_xy(108, y_inicio)
        pdf.cell(92, 5, "2. ACCION CORRECTIVA:", ln=1)
        pdf.set_font("Arial", "", 8.5)
        pdf.set_text_color(30, 30, 30)
        pdf.set_x(108)
        pdf.multi_cell(92, 4.5, _limpiar_texto(r.get("accion_correctiva") or "Pendiente de ejecucion."))
        y_txt_der = pdf.get_y()

        y_fotos = max(y_txt_izq, y_txt_der) + 2
        alto_foto = 0

        tmp_ant = _preparar_miniatura_pdf(r.get("foto_antes"))
        if tmp_ant:
            temporales.append(tmp_ant)
            try:
                pdf.image(tmp_ant, x=15, y=y_fotos, w=65, h=48)
                alto_foto = 50
            except Exception:
                pass

        tmp_des = _preparar_miniatura_pdf(r.get("foto_despues"))
        if tmp_des:
            temporales.append(tmp_des)
            try:
                pdf.image(tmp_des, x=113, y=y_fotos, w=65, h=48)
                alto_foto = 50
            except Exception:
                pass

        pdf.set_y(y_fotos + alto_foto + 4)
        pdf.set_draw_color(200, 200, 200)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)
        gc.collect()

    pdf.output(ruta_salida)
    for t in temporales:
        if os.path.exists(t):
            try:
                os.remove(t)
            except Exception:
                pass

def generar_pdf_mantenimiento(lista_maq, operacion, sub_sede, nota_mant, ruta_salida):
    pdf = ReporteFOSSO("REPORTE DE MANTENIMIENTO", f"Sede: {operacion} - {sub_sede}")
    pdf.add_page()
    temporales = []

    if nota_mant:
        pdf.set_fill_color(232, 245, 233)
        pdf.set_font("Arial", "B", 9)
        pdf.multi_cell(0, 6, _limpiar_texto(f"DIRECTIVA GERENCIAL: {nota_mant}"), border=1, fill=True)
        pdf.ln(4)

    for m in lista_maq:
        if pdf.get_y() > 225:
            pdf.add_page()
        pdf.set_fill_color(240, 244, 241)
        pdf.set_font("Arial", "B", 9.5)
        pdf.cell(0, 7, _limpiar_texto(f"[{m.get('codigo_tag', 'S/C')}] {m.get('nombre_equipo', '')} - Estado: {m.get('estado', '')}"), border=1, ln=1, fill=True)
        pdf.set_font("Arial", "", 8.5)
        pdf.cell(0, 5, _limpiar_texto(f"Area: {m.get('area_operativa', '')} | Frecuencia: {m.get('frecuencia_dias', 30)} dias | Ultimo Mant.: {m.get('ultimo_mantenimiento', '')}"), ln=1)
        if m.get("anomalia"):
            pdf.multi_cell(0, 5, _limpiar_texto(f"Anomalia / Detalle: {m.get('anomalia')}"))
        tmp_eq = _preparar_miniatura_pdf(m.get("foto_estado"))
        if tmp_eq:
            temporales.append(tmp_eq)
            try:
                pdf.image(tmp_eq, x=15, y=pdf.get_y() + 1, w=55, h=40)
                pdf.ln(43)
            except Exception:
                pass
        pdf.ln(3)
        gc.collect()

    pdf.output(ruta_salida)
    for t in temporales:
        if os.path.exists(t):
            try:
                os.remove(t)
            except Exception:
                pass

def generar_pdf_ssoma_checklists(historial, operacion, sub_sede, ruta_salida):
    pdf = ReporteFOSSO("REPORTE DE FORMATOS OPERATIVOS (BPM / POES)", f"Sede: {operacion} - {sub_sede}")
    pdf.add_page()
    for c in historial:
        if pdf.get_y() > 245:
            pdf.add_page()
        pct = round((c["total_conformes"] / c["total_items"] * 100), 1) if c["total_items"] else 100
        pdf.set_font("Arial", "B", 9)
        pdf.set_fill_color(240, 244, 241)
        pdf.cell(0, 6, _limpiar_texto(f"{c['fecha']} | Turno: {c['turno']} | {c['tipo_checklist']}"), border=1, ln=1, fill=True)
        pdf.set_font("Arial", "", 8.5)
        pdf.cell(0, 5, _limpiar_texto(f"Cumplimiento: {c['total_conformes']}/{c['total_items']} ({pct}%) | Inspector: {c['registrado_por']}"), ln=1)
        if c.get("observaciones"):
            pdf.multi_cell(0, 5, _limpiar_texto(f"Observaciones: {c['observaciones']}"))
        pdf.ln(3)
    pdf.output(ruta_salida)

def generar_pdf_condiciones_riesgo(condiciones, operacion, sub_sede, ruta_salida):
    pdf = ReporteFOSSO("REPORTE DE CONDICIONES INSEGURAS (SSOMA)", f"Sede: {operacion} - {sub_sede}")
    pdf.add_page()
    temporales = []
    for cd in condiciones:
        if pdf.get_y() > 220:
            pdf.add_page()
        pdf.set_font("Arial", "B", 9.5)
        pdf.set_fill_color(253, 237, 236)
        pdf.cell(0, 7, _limpiar_texto(f"ID #{cd['id']} | Riesgo: {cd['nivel_criticidad']} | Fecha: {cd['fecha_registro']}"), border=1, ln=1, fill=True)
        pdf.set_font("Arial", "", 8.5)
        pdf.cell(0, 5, _limpiar_texto(f"Ubicacion: {cd['ubicacion']} | Reportado por: {cd['registrado_por']}"), ln=1)
        pdf.multi_cell(0, 5, _limpiar_texto(f"Detalle: {cd['descripcion_riesgo']}"))
        tmp_r = _preparar_miniatura_pdf(cd.get("foto_evidencia"))
        if tmp_r:
            temporales.append(tmp_r)
            try:
                pdf.image(tmp_r, x=15, y=pdf.get_y() + 1, w=60, h=44)
                pdf.ln(47)
            except Exception:
                pass
        pdf.ln(3)
        gc.collect()
    pdf.output(ruta_salida)
    for t in temporales:
        if os.path.exists(t):
            try:
                os.remove(t)
            except Exception:
                pass

def generar_pdf_charlas(charlas, operacion, sub_sede, ruta_salida):
    pdf = ReporteFOSSO("REPORTE DE CAPACITACIONES 5 MINUTOS", f"Sede: {operacion} - {sub_sede}")
    pdf.add_page()
    temporales = []
    for ch in charlas:
        if pdf.get_y() > 215:
            pdf.add_page()
        pdf.set_font("Arial", "B", 9.5)
        pdf.set_fill_color(240, 244, 241)
        pdf.cell(0, 7, _limpiar_texto(f"{ch['fecha']} {ch['hora']} | Tema: {ch['tema']}"), border=1, ln=1, fill=True)
        pdf.set_font("Arial", "", 8.5)
        pdf.cell(0, 5, _limpiar_texto(f"Instructor: {ch['instructor']} | Participantes: {ch['num_asistentes']}"), ln=1)
        y_img = pdf.get_y() + 2
        alto = 0
        t1 = _preparar_miniatura_pdf(ch.get("foto_evidencia"))
        if t1:
            temporales.append(t1)
            try:
                pdf.image(t1, x=15, y=y_img, w=60, h=44)
                alto = 46
            except Exception:
                pass
        t2 = _preparar_miniatura_pdf(ch.get("foto_asistencia"))
        if t2:
            temporales.append(t2)
            try:
                pdf.image(t2, x=110, y=y_img, w=60, h=44)
                alto = 46
            except Exception:
                pass
        pdf.set_y(y_img + alto + 4)
        gc.collect()
    pdf.output(ruta_salida)
    for t in temporales:
        if os.path.exists(t):
            try:
                os.remove(t)
            except Exception:
                pass
