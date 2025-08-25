import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import locale

# Configurar locale para R$
locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')

# Conectar ao banco SQLite
conn = sqlite3.connect('financas.db')
cursor = conn.cursor()

# Criar tabela
cursor.execute("""
CREATE TABLE IF NOT EXISTS transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,
    descricao TEXT NOT NULL,
    valor REAL NOT NULL,
    data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()


# Funções principais
def adicionar_transacao():
    tipo = tipo_var.get()
    descricao = descricao_entry.get()
    valor = valor_entry.get()

    try:
        valor = float(valor.replace(',', '.'))
        if valor <= 0:
            raise ValueError
    except:
        messagebox.showerror("Erro", "Insira um valor válido.")
        return

    if descricao == "":
        messagebox.showerror("Erro", "Insira uma descrição.")
        return

    cursor.execute("INSERT INTO transacoes (tipo, descricao, valor) VALUES (?, ?, ?)",
                   (tipo, descricao, valor))
    conn.commit()
    atualizar_interface()
    limpar_campos()


def deletar_transacao():
    selected = tree.focus()
    if selected:
        item = tree.item(selected)
        transacao_id = item['values'][0]
        cursor.execute("DELETE FROM transacoes WHERE id = ?", (transacao_id,))
        conn.commit()
        atualizar_interface()
    else:
        messagebox.showwarning("Atenção", "Selecione uma transação para excluir.")


def atualizar_interface():
    # Limpa tabela
    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT * FROM transacoes ORDER BY data DESC")
    transacoes = cursor.fetchall()

    saldo = 0.0

    for transacao in transacoes:
        trans_id, tipo, descricao, valor, data = transacao
        if tipo == "Receita":
            saldo += valor
        else:
            saldo -= valor

        tree.insert("", "end", values=(
            trans_id,
            tipo,
            descricao,
            locale.currency(valor, grouping=True),
            data.split(' ')[0]
        ))

    saldo_label.config(text=f"Saldo atual: {locale.currency(saldo, grouping=True)}")


def limpar_campos():
    descricao_entry.delete(0, tk.END)
    valor_entry.delete(0, tk.END)
    tipo_var.set("Receita")


# Janela principal
root = tk.Tk()
root.title("Controle Financeiro Pessoal")
root.geometry("700x500")
root.resizable(False, False)

# Frame de entrada
frame = tk.Frame(root, padx=10, pady=10)
frame.pack(fill="x")

tk.Label(frame, text="Tipo:").grid(row=0, column=0)
tipo_var = tk.StringVar(value="Receita")
tipo_menu = ttk.Combobox(frame, textvariable=tipo_var, values=["Receita", "Despesa"], state="readonly", width=10)
tipo_menu.grid(row=0, column=1, padx=5)

tk.Label(frame, text="Descrição:").grid(row=0, column=2)
descricao_entry = tk.Entry(frame, width=30)
descricao_entry.grid(row=0, column=3, padx=5)

tk.Label(frame, text="Valor:").grid(row=0, column=4)
valor_entry = tk.Entry(frame, width=15)
valor_entry.grid(row=0, column=5, padx=5)

add_btn = tk.Button(frame, text="Adicionar", command=adicionar_transacao, bg="#4CAF50", fg="white")
add_btn.grid(row=0, column=6, padx=10)

# Tabela de histórico
tree_frame = tk.Frame(root)
tree_frame.pack(fill="both", expand=True, padx=10)

cols = ("ID", "Tipo", "Descrição", "Valor", "Data")
tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=100 if col != "Descrição" else 200)

tree.pack(fill="both", expand=True)

# Botão deletar
delete_btn = tk.Button(root, text="Excluir Selecionado", command=deletar_transacao, bg="#f44336", fg="white")
delete_btn.pack(pady=5)

# Saldo
saldo_label = tk.Label(root, text="Saldo atual: R$ 0,00", font=("Arial", 14), pady=10)
saldo_label.pack()

# Iniciar interface
atualizar_interface()
root.mainloop()



