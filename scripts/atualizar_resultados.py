"""Atualiza a base estática dos 30 últimos concursos da Lotofácil."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/lotofacil"
HEADERS = {"Accept": "application/json", "User-Agent": "FechamentoLoto/1.0"}

def consultar(sufixo=""):
    request = Request(f"{API}{sufixo}", headers=HEADERS)
    with urlopen(request, timeout=20) as response:
        return json.load(response)

def main():
    mais_recente = int(consultar()["numero"])
    concursos = []
    for numero in range(mais_recente, mais_recente - 30, -1):
        resultado = consultar(f"/{numero}")
        dezenas = [int(dezena) for dezena in resultado["listaDezenas"]]
        if len(dezenas) != 15:
            raise ValueError(f"Concurso {numero} não retornou 15 dezenas")
        concursos.append({"concurso": numero, "data": resultado.get("dataApuracao"), "dezenas": sorted(dezenas)})
    destino = Path(__file__).parents[1] / "data" / "ultimos-30.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps({"fonte": "CAIXA Loterias", "atualizadoEm": datetime.now(timezone.utc).isoformat(), "concursos": concursos}, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
