"""
Module: ui/client_ui.py
Client User Interface (Terminal & Local Web Dashboard) for RUBIXSQ / RubixCrypt.
Compiles cube tables, directional address ranges, coordinate grids, rotation schedules,
4-bit state machine history ('0000', '0001', '0100', '1000'), Dict[i] row lists,
and message encryption/decryption into a unified client UI.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from ..rubixcrypt import RubixCrypt, fib
from ..states import FOUR_CORE_STATES, EXTENDED_BINARY_STATES
from ..tables import TABLE_ADDRESS_RANGES


class RubixClientUI:
    """
    Compiles all RUBIXSQ / RubixCrypt data into a structured client view model
    and renders both a terminal client UI and an interactive local web UI.
    """

    def __init__(self, descriptor: str = "RUBIXSQ_CLIENT_UI"):
        self.crypt = RubixCrypt(descriptor=descriptor)

    def compile_snapshot(
        self,
        secret: str = "BCADBRYQPTRG1234567890AB",
        custom_array: list = None,
        plaintext: str = "RUBIXSQ_CLIENT_UI_2026",
        table_request: str = "tbl_0",
        use_secrets_rng: bool = False,
    ) -> dict:
        face_key = self.crypt.resolve_table_request(table_request)
        if use_secrets_rng:
            arr = self.crypt.generate_secrets_rand_array(24)
            ok = self.crypt.engine.execute_rotation_sequence(custom_array=arr)
        elif custom_array is not None:
            ok = self.crypt.engine.execute_rotation_sequence(custom_array=custom_array)
        else:
            ok = self.crypt.engine.execute_rotation_sequence(user_secret=secret)

        ciphertext = self.crypt.engine.encrypt_text(plaintext) if ok else ""
        decrypted = self.crypt.engine.decrypt_text(ciphertext) if ok else ""
        sm = self.crypt.engine.state_machine

        return {
            "ok": ok,
            "metadata": self.crypt.metadata,
            "active_table": face_key,
            "address_ranges": TABLE_ADDRESS_RANGES,
            "state_machine": {
                "current_state": sm.state,
                "state_info": FOUR_CORE_STATES.get(sm.state, {}),
                "bool_flag": sm.bool_flag,
                "line_index": sm.line_index,
                "last_error": sm.last_error,
                "history": sm.history,
                "core_states": FOUR_CORE_STATES,
                "extended_states": EXTENDED_BINARY_STATES,
            },
            "crypto": {
                "plaintext": plaintext,
                "ciphertext_hex": ciphertext,
                "decrypted": decrypted,
                "fib_sample": fib(8),
                "dict_row_lists": self.crypt.row_dict_lists,
                "audit_log_count": len(self.crypt.engine.audit_log),
                "audit_sample": self.crypt.engine.audit_log[:6],
            },
            "selected_face_grid": self.crypt.engine.faces[face_key],
            "tbl_0_grid": self.crypt.engine.faces["tbl_0"],
        }

    def render_terminal_ui(self, snapshot: dict) -> str:
        sm = snapshot["state_machine"]
        cr = snapshot["crypto"]
        meta = snapshot["metadata"]
        lines = [
            "=" * 72,
            f"RUBIXSQ CLIENT UI  |  Descriptor: {meta['descriptor']}  |  UUID: {meta['uuid']}",
            f"Locale: {meta['locale']}  |  Table: {snapshot['active_table']}  |  State: {sm['current_state']} (bool={sm['bool_flag']})",
            "=" * 72,
            f"Plaintext  : {cr['plaintext']}",
            f"Ciphertext : {cr['ciphertext_hex']}",
            f"Decrypted  : {cr['decrypted']}",
            f"Fib(8)     : {cr['fib_sample']}",
            f"Audit Steps: {cr['audit_log_count']}  |  Dict Lists: {cr['dict_row_lists']}",
            "-" * 72,
            f"Selected Face ({snapshot['active_table']}) Rows 00-03:",
        ]
        for idx, row in enumerate(snapshot["selected_face_grid"][:4]):
            lines.append(f"  Row {idx:02d}: " + " ".join(str(c) for c in row))
        lines.append("=" * 72)
        return "\n".join(lines)

    def render_html_ui(self, snapshot: dict) -> str:
        payload_json = json.dumps(snapshot)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>RUBIXSQ Client UI</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 20px; background: #0f172a; color: #e2e8f0; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 16px; margin-bottom: 16px; }}
  h1, h2 {{ margin: 0 0 10px 0; color: #38bdf8; }}
  label {{ display: inline-block; margin-right: 12px; font-size: 14px; }}
  input, select, button {{ padding: 6px 10px; border-radius: 4px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; }}
  button {{ background: #0284c7; border-color: #0284c7; cursor: pointer; font-weight: 600; }}
  button:hover {{ background: #0369a1; }}
  table {{ border-collapse: collapse; width: 100%; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }}
  th, td {{ border: 1px solid #334155; padding: 4px 6px; text-align: center; }}
  th {{ background: #0f172a; color: #7dd3fc; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; word-break: break-all; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
</style>
</head>
<body>
  <div class="card">
    <h1>RUBIXSQ / RubixCrypt Client Dashboard</h1>
    <form method="POST" action="/">
      <label>Secret: <input id="secretInput" name="secret" value="BCADBRYQPTRG1234567890AB" size="26" /></label>
      <label>Plaintext: <input id="textInput" name="plaintext" value="RUBIXSQ_CLIENT_UI_2026" size="24" /></label>
      <label>Table:
        <select id="tableSelect" name="table">
          <option value="tbl_0">tbl_0</option>
          <option value="tbl_x1">tbl_x1</option>
          <option value="tbl_x2">tbl_x2</option>
          <option value="tbl_neg1">tbl_neg1</option>
          <option value="tbl_y1">tbl_y1</option>
          <option value="tbl_y2">tbl_y2</option>
        </select>
      </label>
      <label><input type="checkbox" name="use_secrets_rng" value="1" /> Use secrets RNG</label>
      <button type="submit">Run &amp; Update UI</button>
    </form>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Session &amp; State Machine</h2>
      <div id="stateSummary" class="mono"></div>
    </div>
    <div class="card">
      <h2>Cipher Output &amp; Audit</h2>
      <div id="cryptoSummary" class="mono"></div>
    </div>
  </div>

  <div class="card">
    <h2>Active Face Matrix (16x16)</h2>
    <div id="faceTable"></div>
  </div>

  <script>
    const DATA = {payload_json};
    document.getElementById("stateSummary").innerHTML =
      `Descriptor: ${{DATA.metadata.descriptor}}<br>` +
      `UUID: ${{DATA.metadata.uuid}}<br>` +
      `Active State: ${{DATA.state_machine.current_state}} (bool=${{DATA.state_machine.bool_flag}})<br>` +
      `Line Index: ${{DATA.state_machine.line_index}} | Audit Steps: ${{DATA.crypto.audit_log_count}}`;

    document.getElementById("cryptoSummary").innerHTML =
      `Table: ${{DATA.active_table}}<br>` +
      `Plaintext: ${{DATA.crypto.plaintext}}<br>` +
      `Ciphertext: ${{DATA.crypto.ciphertext_hex}}<br>` +
      `Decrypted: ${{DATA.crypto.decrypted}}<br>` +
      `Fib(8): [${{DATA.crypto.fib_sample.join(", ")}}]`;

    const grid = DATA.selected_face_grid || [];
    let html = "<table><thead><tr><th>Row</th>";
    for (let c = 0; c < 16; c++) html += `<th>C${{c.toString(16).toUpperCase()}}</th>`;
    html += "</tr></thead><tbody>";
    grid.forEach((row, r) => {{
      html += `<tr><th>${{r.toString(16).toUpperCase().padStart(2, "0")}}</th>`;
      row.forEach(cell => {{ html += `<td>${{cell}}</td>`; }});
      html += "</tr>";
    }});
    html += "</tbody></table>";
    document.getElementById("faceTable").innerHTML = html;
  </script>
</body>
</html>"""

    def serve(self, host: str = "127.0.0.1", port: int = 8080):
        """
        Starts a lightweight local HTTP client UI server.
        """
        ui_instance = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                snap = ui_instance.compile_snapshot()
                body = ui_instance.render_html_ui(snap).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8")
                form = parse_qs(raw)
                secret = form.get("secret", ["BCADBRYQPTRG1234567890AB"])[0]
                plaintext = form.get("plaintext", ["RUBIXSQ_CLIENT_UI_2026"])[0]
                table = form.get("table", ["tbl_0"])[0]
                use_rng = "use_secrets_rng" in form
                snap = ui_instance.compile_snapshot(
                    secret=secret,
                    plaintext=plaintext,
                    table_request=table,
                    use_secrets_rng=use_rng,
                )
                body = ui_instance.render_html_ui(snap).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                return

        server = ThreadingHTTPServer((host, port), Handler)
        print(f"RUBIXSQ Client UI running at http://{host}:{port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()


if __name__ == "__main__":
    ui = RubixClientUI()
    snap = ui.compile_snapshot()
    print(ui.render_terminal_ui(snap))
