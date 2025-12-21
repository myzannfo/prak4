import sys
import argparse
from lark import Lark, Transformer, v_args

GRAMMAR_FILE = "grammar.lark"

class ConfigTransformer(Transformer):
    def number(self, n):
        return int(n[0])
    
    def const_def(self, items):
        name, value = items
        return ("const", name, value)
    
    def dict(self, items):
        return dict(items)
    
    def pair(self, items):
        name, value = items
        return (name, value)
    
    def const_ref(self, items):
        return ("const_ref", items[0])
    
    def NAME(self, n):
        return n.value
    
    def config(self, items):
        constants = {}
        result = {}
        for item in items:
            if isinstance(item, tuple) and item[0] == "const":
                # Это объявление константы
                _, name, value = item
                constants[name] = value
            elif isinstance(item, dict):
                # Это словарь
                result.update(item)
            # Игнорируем другие типы (если есть)
        
        # Подстановка констант
        def replace_consts(obj):
            if isinstance(obj, dict):
                return {k: replace_consts(v) for k, v in obj.items()}
            elif isinstance(obj, tuple) and obj[0] == "const_ref":
                return constants.get(obj[1], obj)
            else:
                return obj
        
        return replace_consts(result)

def parse_config(input_text):
    with open(GRAMMAR_FILE, "r") as f:
        grammar = f.read()
    parser = Lark(grammar, parser="lalr", transformer=ConfigTransformer())
    return parser.parse(input_text)

def to_toml(data, level=0):
    lines = []
    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"[{key}]")
            lines.append(to_toml(value, level + 1))
        else:
            lines.append(f"{key} = {value}")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Конфигурационный парсер (вариант 10)")
    parser.add_argument("-i", "--input", required=True, help="Входной файл")
    parser.add_argument("-o", "--output", required=True, help="Выходной файл (TOML)")
    args = parser.parse_args()
    
    with open(args.input, "r", encoding="utf-8") as f:
        input_text = f.read()
    
    try:
        parsed = parse_config(input_text)
        toml_output = to_toml(parsed)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(toml_output)
        print(f"✅ Успешно сконвертировано в {args.output}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()