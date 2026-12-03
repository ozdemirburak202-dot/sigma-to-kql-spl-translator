# sigma-to-kql-spl-translator
CI
# sigma-to-kql-spl-translator

Tespit kural tanımlarını KQL ve SPL sorgularına çeviren ve eşlenmeyen alanları raporlayan araç.

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python translator.py --rule samples/sample_data.json --config config/rules.json --target kql
pytest -v

#### `config/rules.json`
```json
{
  "kql": {
    "process": "InitiatingProcessFileName",
    "command": "ProcessCommandLine",
    "user": "AccountName"
  },
  "spl": {
    "process": "process_name",
    "command": "process_command_line",
    "user": "user"
  }
}
