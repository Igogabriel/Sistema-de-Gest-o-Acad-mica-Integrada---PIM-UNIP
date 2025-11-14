import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json, os, hashlib, datetime
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import random
import ctypes

class PIMSystem:
    def __init__(self):
        """Inicializa o sistema PIM UNIP - Plataforma Educacional Integrada"""
        self.root = tk.Tk()
        self.root.title("PIM UNIP - Plataforma Educacional (Completa com IA)")
        self.root.geometry("1200x800")

        # Criar diretórios necessários para armazenamento de dados
        Path("data").mkdir(exist_ok=True)
        Path("data/quizzes").mkdir(exist_ok=True)
        Path("resources/uploads").mkdir(exist_ok=True, parents=True)

        self.current_user = None
        self.content_area = None
        self.c_lib = None  # Para o módulo C
        
        print("[PIM] Sistema iniciando...")
        self.setup_initial_data()
        self.load_c_module()  # Carrega módulo C
        
        print('[PIM] Dados iniciais prontos. Exibindo tela de boas-vindas...')
        self.show_welcome_screen()

    def load_c_module(self):
        """Carrega o módulo C para ordenação de arrays"""
        try:
            if os.name == 'nt':  # Windows
                lib_name = 'c_module.dll'
            else:  # Linux/Mac
                lib_name = './libc_module.so'
            
            if os.path.exists(lib_name):
                self.c_lib = ctypes.CDLL(lib_name)



                
                # Definir os tipos dos parâmetros da função
                self.c_lib.sort_int_array.argtypes = [
                    ctypes.POINTER(ctypes.c_int), 
                    ctypes.c_int
                ]
                self.c_lib.sort_int_array.restype = None
                print(f"[PIM] ✅ Módulo C '{lib_name}' carregado com sucesso!")
            else:
                print(f"[PIM] ⚠️ Módulo C '{lib_name}' não encontrado. Usando fallback Python.")
                self.c_lib = None
                
        except Exception as e:
            print(f"[PIM] ❌ Erro ao carregar módulo C: {e}")
            self.c_lib = None

    def sort_with_c(self, arr):
        """Usa o módulo C para ordenar um array de inteiros"""
        if not self.c_lib or not arr:
            # Fallback para Python se módulo C não estiver disponível
            return sorted(arr)
        
        try:
            # Converter lista Python para array C
            n = len(arr)
            arr_c = (ctypes.c_int * n)(*arr)
            
            # Chamar função C
            self.c_lib.sort_int_array(arr_c, n)
            
            # Converter de volta para lista Python
            return list(arr_c)
        except Exception as e:
            print(f"[PIM] ❌ Erro ao usar módulo C, usando sorted(): {e}")
            return sorted(arr)

    def demonstrate_c_integration(self):
        """Demonstra a integração com o módulo C"""
        if not hasattr(self, 'c_lib') or not self.c_lib:
            messagebox.showinfo("Módulo C", "Módulo C não está disponível!")
            return
        
        # Exemplo de uso do módulo C
        numbers = [random.randint(1, 100) for _ in range(10)]
        original = numbers.copy()
        
        sorted_c = self.sort_with_c(numbers)
        sorted_python = sorted(numbers)
        
        result = f"""📊 Demonstração do Módulo C

Array original: {original}
Ordenado com C: {sorted_c}
Ordenado com Python: {sorted_python}

✅ Resultados idênticos: {sorted_c == sorted_python}
🔧 Módulo C carregado: {self.c_lib is not None}"""
        
        messagebox.showinfo("Integração com Módulo C", result)

    def setup_initial_data(self):# type: ignore
        """Configura dados iniciais do sistema"""
        
        # USUÁRIOS INICIAIS
        users_path = "data/users.json"
        if not os.path.exists(users_path):
            users = [
                {"id":1,"email":"admin@unip.local","name":"Administrador","role":"admin","password":self.hash_password("admin123"),"campus":"Tatuape"},
                {"id":2,"email":"prof@unip.local","name":"Professor Demo","role":"teacher","password":self.hash_password("prof123"),"campus":"Marques"},
                {"id":3,"email":"aluno@unip.local","name":"Aluno Demo","role":"student","password":self.hash_password("aluno123"),"campus":"Norte"},
                {"id":4,"email":"igor.gabriel@unip.local","name":"Igor Gabriel","role":"student","password":self.hash_password("aluno123"),"campus":"Tatuape"},
                {"id":5,"email":"kleber.lopes@unip.local","name":"Kleber Lopes","role":"student","password":self.hash_password("aluno123"),"campus":"Tatuape"}
            ]
            self.save_json("users", users)

        # DISCIPLINAS COM QUESTÕES PARA QUIZ
        disc_path = "data/disciplines.json"
        if not os.path.exists(disc_path):
            disciplines = [
                {
                    "id":1,
                    "code":"ESW",
                    "name":"Engenharia de Software",
                    "questoes": [
                        {
                            "pergunta": "Qual é o principal objetivo da Engenharia de Software?",
                            "opcoes": [
                                "Desenvolver software de qualidade de maneira sistemática e controlada",
                                "Criar hardware para computadores",
                                "Reparar computadores com defeito",
                                "Vender softwares no mercado"
                            ],
                            "resposta": 0
                        },
                        {
                            "pergunta": "O que é um requisito funcional?",
                            "opcoes": [
                                "Uma funcionalidade que o sistema deve executar",
                                "Um requisito de desempenho do sistema",
                                "Uma característica de segurança",
                                "Uma restrição de hardware"
                            ],
                            "resposta": 0
                        }
                    ]
                },
                {
                    "id":2,
                    "code":"C_PROG",
                    "name":"Programação em C",
                    "questoes": [
                        {
                            "pergunta": "O que é a linguagem de programação C?",
                            "opcoes": [
                                "Linguagem de programação estruturada de propósito geral",
                                "Linguagem de marcação para web",
                                "Linguagem de banco de dados",
                                "Linguagem para desenvolvimento mobile"
                            ],
                            "resposta": 0
                        }
                    ]
                }
            ]
            self.save_json("disciplines", disciplines)

        # DADOS DE EXEMPLO PARA ALUNOS
        students_path = "data/students.json"
        if not os.path.exists(students_path):
            students = [
                {"id":1,"nome":"Aluno Demo","email":"aluno@unip.local","np1":7.5,"np2":8.0,"pim":9.0,"turma":"T01"},
                {"id":2,"nome":"Igor Gabriel","email":"igor.gabriel@unip.local","np1":8.0,"np2":8.0,"pim":10.0,"turma":"T01"},
                {"id":3,"nome":"Kleber Lopes","email":"kleber.lopes@unip.local","np1":6.5,"np2":7.0,"pim":8.0,"turma":"T02"}
            ]
            self.save_json("students", students)

        # TURMAS INICIAIS
        turmas_path = "data/turmas.json"
        if not os.path.exists(turmas_path):
            turmas = [
                {"id":1,"codigo":"T01","disciplina":"Engenharia de Software","professor":"Professor Demo","alunos":["aluno@unip.local","igor.gabriel@unip.local"]},
                {"id":2,"codigo":"T02","disciplina":"Programação em C","professor":"Professor Demo","alunos":["kleber.lopes@unip.local"]}
            ]
            self.save_json("turmas", turmas)

        # ATIVIDADES INICIAIS
        activities_path = "data/activities.json"
        if not os.path.exists(activities_path):
            activities = [
                {
                    "id": 1,
                    "titulo": "Trabalho de Engenharia de Software",
                    "disciplina": "Engenharia de Software",
                    "descricao": "Desenvolver um documento de requisitos para um sistema de biblioteca",
                    "data_entrega": "25/12/2024",
                    "criado_por": "Professor Demo",
                    "arquivo": None
                },
                {
                    "id": 2,
                    "titulo": "Projeto em C",
                    "disciplina": "Programação em C", 
                    "descricao": "Implementar um sistema de cadastro de alunos em C",
                    "data_entrega": "30/12/2024",
                    "criado_por": "Professor Demo",
                    "arquivo": None
                }
            ]
            self.save_json("activities", activities)

        # ARQUIVOS GENÉRICOS
        for fname in ["files","grades","questions","quiz_results","frequencia"]:
            p = f"data/{fname}.json"
            if not os.path.exists(p):
                self.save_json(fname, [])

    def hash_password(self, s): # type: ignore
        """Gera hash SHA256 para senha"""
        return hashlib.sha256(s.encode()).hexdigest()

    def verify_password(self, password, hashed):# type: ignore
        """Verifica se a senha corresponde ao hash armazenado"""
        return self.hash_password(password) == hashed

    def load_json(self, name):# type: ignore
        """Carrega dados de arquivo JSON com tratamento de erro"""
        p = f"data/{name}.json"
        try:
            with open(p,'r',encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_json(self, name, data): # type: ignore
        """Salva dados em arquivo JSON com formatação"""
        p = f"data/{name}.json"
        try:
            with open(p,'w',encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erro ao salvar {name}: {e}")

    def clear_screen(self): # type: ignore
        """Limpa toda a tela removendo todos os widgets"""
        for w in self.root.winfo_children():
            w.destroy()

    def show_welcome_screen(self):# type: ignore
        """Exibe tela de boas-vindas"""
        self.clear_screen()
        main_frame = ttk.Frame(self.root, padding=40)
        main_frame.pack(expand=True, fill='both')
        
        ttk.Label(main_frame, text="🎓 SISTEMA PIM UNIP", font=('Arial',20,'bold')).pack(pady=20)
        ttk.Label(main_frame, text="Plataforma Educacional Integrada", font=('Arial',12)).pack(pady=10)

        campus_text = "Tatuape | Marques | Norte"
        ttk.Label(main_frame, text=campus_text).pack()

        # Status do módulo C
        c_status = "✅ Módulo C ATIVO" if self.c_lib else "⚠️ Modo Python"
        ttk.Label(main_frame, text=f"Status: {c_status}").pack(pady=5)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=40)
        ttk.Button(btn_frame, text="📝 CADASTRAR", command=self.show_register, width=20).pack(pady=10)
        ttk.Button(btn_frame, text="🔐 LOGIN", command=self.show_login, width=20).pack(pady=10)
        ttk.Button(btn_frame, text="👑 ENTRAR COMO ADMIN", command=self.show_admin_login, width=20).pack(pady=10)

        demo_frame = ttk.LabelFrame(main_frame, text="👤 USUÁRIOS DEMO", padding=10)
        demo_frame.pack(pady=20, fill='x')
        demo_text = "Admin: admin@unip.local / admin123\nProfessor: prof@unip.local / prof123\nAluno: aluno@unip.local / aluno123"
        ttk.Label(demo_frame, text=demo_text, justify='left').pack()

    # ... (ADICIONE AQUI TODOS OS OUTROS MÉTODOS: show_admin_login, show_register, show_login, show_dashboard, etc.)

    def show_dashboard(self):# type: ignore
        """Exibe dashboard principal com menu lateral"""
        self.clear_screen()
        
        # Sidebar
        sidebar = ttk.Frame(self.root, width=200)
        sidebar.pack(side='left', fill='y', padx=5, pady=5)
        
        # Área de conteúdo
        content = ttk.Frame(self.root)
        content.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        # Cabeçalho
        header = ttk.Frame(content)
        header.pack(fill='x', pady=10)
        user_info = f"👤 {self.current_user['name']} ({self.current_user['role'].upper()}) - Campus: {self.current_user['campus']}"# type: ignore
        ttk.Label(header, text=user_info, font=('Arial',12,'bold')).pack(side='left')
        ttk.Button(header, text="🚪 Sair", command=self.show_welcome_screen).pack(side='right')

        # Botões do menu baseados no tipo de usuário
        role_val = self.current_user.get('role','student') # type: ignore
        
        buttons = [
            ("📊 Disciplinas", self.show_disciplines),
            ("📚 Materiais", self.show_materials),
            ("📈 Gráficos", self.show_charts),
            ("🎯 Atividades", self.show_activities),
            ("👥 Alunos", self.show_students),
            ("🏫 Turmas", self.show_turmas),
            ("🤖 IA - Assistente", self.show_ai_assistant)
        ]
        
        if role_val in ('teacher','professor','admin'):
            buttons.append(("💯 Lançar Notas", self.show_grade_entry))
            buttons.append(("📋 Frequência", self.show_frequencia))
        
        if role_val == 'admin':
            buttons.append(("👑 Painel Admin", self.show_admin_panel))
            buttons.append(("⚙️ Teste Módulo C", self.demonstrate_c_integration))

        # Criar botões no sidebar
        for text, cmd in buttons:
            ttk.Button(sidebar, text=text, command=cmd, width=15).pack(pady=5)

        # Área de conteúdo dinâmico
        self.content_area = ttk.Frame(content)
        self.content_area.pack(fill='both', expand=True, pady=20)
        
        # Exibe disciplinas por padrão
        self.show_disciplines()

    def show_charts(self): # type: ignore
        """Exibe gráficos de desempenho usando matplotlib"""
        self.clear_content()
        ttk.Label(self.content_area, text="📈 GRÁFICOS DE DESEMPENHO", font=('Arial',14,'bold')).pack(pady=20)
        
        students = self.load_json("students")
        if not students:
            ttk.Label(self.content_area, text="Nenhum dado disponível").pack()
            return
        
        # Calcular médias
        medias = []
        nomes = []
        
        for student in students:
            np1 = student.get('np1', 0)
            np2 = student.get('np2', 0)
            pim = student.get('pim', 0)
            media = (np1 * 40 + np2 * 40 + pim * 20) / 100
            medias.append(media)
            nomes.append(student.get('nome', f"Aluno {len(nomes)+1}"))
        
        # Criar gráficos
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Gráfico 1: Médias dos alunos
        colors = ['green' if m >= 7 else 'red' for m in medias]
        bars = ax1.bar(nomes, medias, color=colors)
        ax1.set_title("Médias dos Alunos")
        ax1.set_ylabel("Média")
        ax1.set_xlabel("Alunos")
        ax1.tick_params(axis='x', rotation=45)
        ax1.axhline(y=7, color='red', linestyle='--', label='Mínimo para aprovação')
        ax1.legend()
        
        # Adicionar valores nas barras
        for bar, media in zip(bars, medias):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{media:.1f}', ha='center', va='bottom')
        
        # Gráfico 2: Distribuição de status
        aprovados = len([m for m in medias if m >= 7])
        reprovados = len([m for m in medias if m < 7])
        labels = ['Aprovados', 'Reprovados']
        sizes = [aprovados, reprovados]
        colors_pie = ['green', 'red']
        ax2.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors_pie, startangle=90)
        ax2.set_title("Distribuição de Status")
        
        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, self.content_area)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=20, pady=10)

    def clear_content(self):# type: ignore
        """Limpa apenas a área de conteúdo"""
        if self.content_area:
            for widget in self.content_area.winfo_children():
                widget.destroy()

    # ... (ADICIONE TODOS OS OUTROS MÉTODOS DO SEU SISTEMA AQUI)

    def show_dashboard(self):# type: ignore
        """Exibe dashboard principal com menu lateral"""
        self.clear_screen()
        
        # Sidebar
        sidebar = ttk.Frame(self.root, width=200)
        sidebar.pack(side='left', fill='y', padx=5, pady=5)
        
        # Área de conteúdo
        content = ttk.Frame(self.root)
        content.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        # Cabeçalho
        header = ttk.Frame(content)
        header.pack(fill='x', pady=10)
        user_info = f"👤 {self.current_user['name']} ({self.current_user['role'].upper()}) - Campus: {self.current_user['campus']}" # type: ignore
        ttk.Label(header, text=user_info, font=('Arial',12,'bold')).pack(side='left')
        ttk.Button(header, text="🚪 Sair", command=self.show_welcome_screen).pack(side='right')

        # Botões do menu baseados no tipo de usuário
        role_val = self.current_user.get('role','student') # type: ignore
        
        buttons = [
            ("📊 Disciplinas", self.show_disciplines),
            ("📚 Materiais", self.show_materials),
            ("📈 Gráficos", self.show_charts),
            ("🎯 Atividades", self.show_activities),
            ("👥 Alunos", self.show_students),
            ("🏫 Turmas", self.show_turmas),
            ("🤖 IA - Assistente", self.show_ai_assistant)
        ]
        
        if role_val in ('teacher','professor','admin'):
            buttons.append(("💯 Lançar Notas", self.show_grade_entry))
            buttons.append(("📋 Frequência", self.show_frequencia))
        
        if role_val == 'admin':
            buttons.append(("👑 Painel Admin", self.show_admin_panel))
            buttons.append(("⚙️ Teste Módulo C", self.demonstrate_c_integration))  # Novo botão para admin
        else:
            buttons.append(("👤 Meu Perfil", self.show_profile))

        # Criar botões no sidebar
        for text, cmd in buttons:
            ttk.Button(sidebar, text=text, command=cmd, width=15).pack(pady=5)

        # Área de conteúdo dinâmico
        self.content_area = ttk.Frame(content)
        self.content_area.pack(fill='both', expand=True, pady=20)
        
        # Exibe disciplinas por padrão
        self.show_disciplines()

    def setup_initial_data(self):
        """Configura dados iniciais do sistema"""
        
        # USUÁRIOS INICIAIS
        users_path = "data/users.json"
        if not os.path.exists(users_path):
            users = [
                {"id":1,"email":"admin@unip.local","name":"Administrador","role":"admin","password":self.hash_password("admin123"),"campus":"Tatuape"},
                {"id":2,"email":"prof@unip.local","name":"Professor Demo","role":"teacher","password":self.hash_password("prof123"),"campus":"Marques"},
                {"id":3,"email":"aluno@unip.local","name":"Aluno Demo","role":"student","password":self.hash_password("aluno123"),"campus":"Norte"},
                {"id":4,"email":"igor.gabriel@unip.local","name":"Igor Gabriel","role":"student","password":self.hash_password("aluno123"),"campus":"Tatuape"},
                {"id":5,"email":"kleber.lopes@unip.local","name":"Kleber Lopes","role":"student","password":self.hash_password("aluno123"),"campus":"Tatuape"}
            ]
            self.save_json("users", users)

        # DISCIPLINAS COM QUESTÕES PARA QUIZ
        disc_path = "data/disciplines.json"
        if not os.path.exists(disc_path):
            disciplines = [
                {
                    "id":1,
                    "code":"ESW",
                    "name":"Engenharia de Software",
                    "questoes": [
                        {
                            "pergunta": "Qual é o principal objetivo da Engenharia de Software?",
                            "opcoes": [
                                "Desenvolver software de qualidade de maneira sistemática e controlada",
                                "Criar hardware para computadores",
                                "Reparar computadores com defeito",
                                "Vender softwares no mercado"
                            ],
                            "resposta": 0
                        },
                        {
                            "pergunta": "O que é um requisito funcional?",
                            "opcoes": [
                                "Uma funcionalidade que o sistema deve executar",
                                "Um requisito de desempenho do sistema",
                                "Uma característica de segurança",
                                "Uma restrição de hardware"
                            ],
                            "resposta": 0
                        },
                        {
                            "pergunta": "O que é UML?",
                            "opcoes": [
                                "Linguagem de modelagem unificada para visualizar o design de sistemas",
                                "Linguagem de programação para web",
                                "Metodologia de desenvolvimento ágil",
                                "Ferramenta de teste de software"
                            ],
                            "resposta": 0
                        }
                    ]
                },
                {
                    "id":2,
                    "code":"C_PROG",
                    "name":"Programação em C",
                    "questoes": [
                        {
                            "pergunta": "O que é a linguagem de programação C?",
                            "opcoes": [
                                "Linguagem de programação estruturada de propósito geral",
                                "Linguagem de marcação para web",
                                "Linguagem de banco de dados",
                                "Linguagem para desenvolvimento mobile"
                            ],
                            "resposta": 0
                        },
                        {
                            "pergunta": "Para que serve o comando 'printf' em C?",
                            "opcoes": [
                                "Exibir dados na tela",
                                "Ler dados do teclado",
                                "Declarar variáveis",
                                "Fazer operações matemáticas"
                            ],
                            "resposta": 0
                        }
                    ]
                },
                {
                    "id":3,
                    "code":"BDA",
                    "name":"Banco de Dados",
                    "questoes": [
                        {
                            "pergunta": "O que é SQL?",
                            "opcoes": [
                                "Linguagem para gerenciar bancos de dados relacionais",
                                "Sistema operacional",
                                "Linguagem de programação",
                                "Ferramenta de design"
                            ],
                            "resposta": 0
                        }
                    ]
                }
            ]
            self.save_json("disciplines", disciplines)

        # DADOS DE EXEMPLO PARA ALUNOS
        students_path = "data/students.json"
        if not os.path.exists(students_path):
            students = [
                {"id":1,"nome":"Aluno Demo","email":"aluno@unip.local","np1":7.5,"np2":8.0,"pim":9.0,"turma":"T01"},
                {"id":2,"nome":"Igor Gabriel","email":"igor.gabriel@unip.local","np1":8.0,"np2":8.0,"pim":10.0,"turma":"T01"},
                {"id":3,"nome":"Kleber Lopes","email":"kleber.lopes@unip.local","np1":6.5,"np2":7.0,"pim":8.0,"turma":"T02"}
            ]
            self.save_json("students", students)

        # TURMAS INICIAIS
        turmas_path = "data/turmas.json"
        if not os.path.exists(turmas_path):
            turmas = [
                {"id":1,"codigo":"T01","disciplina":"Engenharia de Software","professor":"Professor Demo","alunos":["aluno@unip.local","igor.gabriel@unip.local"]},
                {"id":2,"codigo":"T02","disciplina":"Programação em C","professor":"Professor Demo","alunos":["kleber.lopes@unip.local"]},
                {"id":3,"codigo":"T03","disciplina":"Banco de Dados","professor":"Professor Demo","alunos":["aluno@unip.local","igor.gabriel@unip.local","kleber.lopes@unip.local"]}
            ]
            self.save_json("turmas", turmas)

        # ATIVIDADES INICIAIS
        activities_path = "data/activities.json"
        if not os.path.exists(activities_path):
            activities = [
                {
                    "id": 1,
                    "titulo": "Trabalho de Engenharia de Software",
                    "disciplina": "Engenharia de Software",
                    "descricao": "Desenvolver um documento de requisitos para um sistema de biblioteca",
                    "data_entrega": "25/12/2024",
                    "criado_por": "Professor Demo",
                    "arquivo": None
                },
                {
                    "id": 2,
                    "titulo": "Projeto em C",
                    "disciplina": "Programação em C", 
                    "descricao": "Implementar um sistema de cadastro de alunos em C",
                    "data_entrega": "30/12/2024",
                    "criado_por": "Professor Demo",
                    "arquivo": None
                }
            ]
            self.save_json("activities", activities)

        # ARQUIVOS GENÉRICOS
        for fname in ["files","grades","questions","quiz_results","frequencia"]:
            p = f"data/{fname}.json"
            if not os.path.exists(p):
                self.save_json(fname, [])

    def hash_password(self, s):
        """Gera hash SHA256 para senha"""
        return hashlib.sha256(s.encode()).hexdigest()

    def verify_password(self, password, hashed):
        """Verifica se a senha corresponde ao hash armazenado"""
        return self.hash_password(password) == hashed

    def load_json(self, name):
        """Carrega dados de arquivo JSON com tratamento de erro"""
        p = f"data/{name}.json"
        try:
            with open(p,'r',encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_json(self, name, data):
        """Salva dados em arquivo JSON com formatação"""
        p = f"data/{name}.json"
        try:
            with open(p,'w',encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erro ao salvar {name}: {e}")

    def clear_screen(self):
        """Limpa toda a tela removendo todos os widgets"""
        for w in self.root.winfo_children():
            w.destroy()

    def show_welcome_screen(self):
        """Exibe tela de boas-vindas"""
        self.clear_screen()
        main_frame = ttk.Frame(self.root, padding=40)
        main_frame.pack(expand=True, fill='both')
        
        ttk.Label(main_frame, text="🎓 SISTEMA PIM UNIP", font=('Arial',20,'bold')).pack(pady=20)
        ttk.Label(main_frame, text="Plataforma Educacional Integrada", font=('Arial',12)).pack(pady=10)

        campus_text = "Tatuape | Marques | Norte"
        ttk.Label(main_frame, text=campus_text).pack()

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=40)
        ttk.Button(btn_frame, text="📝 CADASTRAR", command=self.show_register, width=20).pack(pady=10)
        ttk.Button(btn_frame, text="🔐 LOGIN", command=self.show_login, width=20).pack(pady=10)
        ttk.Button(btn_frame, text="👑 ENTRAR COMO ADMIN", command=self.show_admin_login, width=20).pack(pady=10)

        demo_frame = ttk.LabelFrame(main_frame, text="👤 USUÁRIOS DEMO", padding=10)
        demo_frame.pack(pady=20, fill='x')
        demo_text = "Admin: admin@unip.local / admin123\nProfessor: prof@unip.local / prof123\nAluno: aluno@unip.local / aluno123"
        ttk.Label(demo_frame, text=demo_text, justify='left').pack()

    def show_admin_login(self):
        """Exibe tela de login específica para administrador"""
        self.clear_screen()
        main_frame = ttk.Frame(self.root, padding=30)
        main_frame.pack(expand=True, fill='both')
        
        ttk.Label(main_frame, text="👑 LOGIN ADMINISTRADOR", font=('Arial',16,'bold'), foreground='red').pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=30)
        
        ttk.Label(form_frame, text="Email Admin:").grid(row=0,column=0, sticky='w')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=0,column=1,pady=10,padx=10)
        email_entry.insert(0, "admin@unip.local")
        
        ttk.Label(form_frame, text="Senha Admin:").grid(row=1,column=0, sticky='w')
        password_entry = ttk.Entry(form_frame, width=30, show="*")
        password_entry.grid(row=1,column=1,pady=10,padx=10)
        password_entry.insert(0, "admin123")

        def login():
            email = email_entry.get().strip().lower()
            password = password_entry.get().strip()
            users = self.load_json("users")
            
            user = next((u for u in users if u.get('email','').lower() == email), None)
            
            if user and user.get('role') == 'admin' and self.verify_password(password, user.get('password','')):
                name_display = user.get('name', user.get('email','').split('@')[0])
                self.current_user = {
                    'name': name_display, 
                    'email': user.get('email',''), 
                    'role': user.get('role','admin'), 
                    'campus': user.get('campus','Tatuape'),
                    'id': user.get('id')
                }
                messagebox.showinfo("Sucesso", f"Bem-vindo, Administrador {name_display}!")
                self.show_dashboard()
            else:
                messagebox.showerror("Erro", "Credenciais de administrador incorretas!")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="👑 ENTRAR COMO ADMIN", command=login).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="↩ VOLTAR", command=self.show_welcome_screen).pack(side='left', padx=10)
        
        self.root.bind('<Return>', lambda e: login())

    def show_register(self):
        """Exibe tela de cadastro"""
        self.clear_screen()
        main_frame = ttk.Frame(self.root, padding=30)
        main_frame.pack(expand=True, fill='both')
        
        ttk.Label(main_frame, text="📝 CADASTRO", font=('Arial',16,'bold')).pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Nome:").grid(row=0,column=0, sticky='w')
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.grid(row=0,column=1,pady=5,padx=10)
        
        ttk.Label(form_frame, text="Email:").grid(row=1,column=0, sticky='w')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=1,column=1,pady=5,padx=10)
        
        ttk.Label(form_frame, text="Senha:").grid(row=2,column=0, sticky='w')
        password_entry = ttk.Entry(form_frame, width=30, show="*")
        password_entry.grid(row=2,column=1,pady=5,padx=10)
        
        ttk.Label(form_frame, text="Tipo:").grid(row=3,column=0, sticky='w')
        role_combo = ttk.Combobox(form_frame, values=["Aluno","Professor"], state="readonly")
        role_combo.set("Aluno")
        role_combo.grid(row=3,column=1,pady=5,padx=10)
        
        ttk.Label(form_frame, text="Campus:").grid(row=4,column=0, sticky='w')
        campus_combo = ttk.Combobox(form_frame, values=["Tatuape","Marques","Norte"], state="readonly")
        campus_combo.set("Tatuape")
        campus_combo.grid(row=4,column=1,pady=5,padx=10)

        def register():
            name = name_entry.get().strip()
            email = email_entry.get().strip().lower()
            password = password_entry.get().strip()
            role = role_combo.get().lower()
            campus = campus_combo.get().strip()
            
            if not all([name, email, password]):
                messagebox.showerror("Erro", "Preencha todos os campos!")
                return
                
            users = self.load_json("users")
            if any(u.get('email','').lower() == email for u in users):
                messagebox.showerror("Erro", "Email já cadastrado!")
                return
                
            new_user = {
                "id": max([u.get('id',0) for u in users] + [0]) + 1,
                "name": name, 
                "email": email, 
                "role": role, 
                "campus": campus, 
                "password": self.hash_password(password)
            }
            
            users.append(new_user)
            self.save_json("users", users)
            messagebox.showinfo("Sucesso", "Cadastro realizado!")
            self.show_login()

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="📝 CADASTRAR", command=register).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="↩ VOLTAR", command=self.show_welcome_screen).pack(side='left', padx=10)

    def show_login(self):
        """Exibe tela de login"""
        self.clear_screen()
        main_frame = ttk.Frame(self.root, padding=30)
        main_frame.pack(expand=True, fill='both')
        
        ttk.Label(main_frame, text="🔐 LOGIN", font=('Arial',16,'bold')).pack(pady=20)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=30)
        
        ttk.Label(form_frame, text="Email:").grid(row=0,column=0, sticky='w')
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=0,column=1,pady=10,padx=10)
        email_entry.insert(0, "prof@unip.local")
        
        ttk.Label(form_frame, text="Senha:").grid(row=1,column=0, sticky='w')
        password_entry = ttk.Entry(form_frame, width=30, show="*")
        password_entry.grid(row=1,column=1,pady=10,padx=10)
        password_entry.insert(0, "prof123")

        def login():
            email = email_entry.get().strip().lower()
            password = password_entry.get().strip()
            users = self.load_json("users")
            
            user = next((u for u in users if u.get('email','').lower() == email), None)
            
            if user and self.verify_password(password, user.get('password','')):
                name_display = user.get('name', user.get('email','').split('@')[0])
                self.current_user = {
                    'name': name_display, 
                    'email': user.get('email',''), 
                    'role': user.get('role','student'), 
                    'campus': user.get('campus','Tatuape'),
                    'id': user.get('id')
                }
                messagebox.showinfo("Sucesso", f"Bem-vindo, {name_display}!")
                self.show_dashboard()
            else:
                messagebox.showerror("Erro", "Email ou senha incorretos!")

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="🔐 ENTRAR", command=login).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="↩ VOLTAR", command=self.show_welcome_screen).pack(side='left', padx=10)
        
        self.root.bind('<Return>', lambda e: login())

    def show_dashboard(self):
        """Exibe dashboard principal com menu lateral"""
        self.clear_screen()
        
        # Sidebar
        sidebar = ttk.Frame(self.root, width=200)
        sidebar.pack(side='left', fill='y', padx=5, pady=5)
        
        # Área de conteúdo
        content = ttk.Frame(self.root)
        content.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        # Cabeçalho
        header = ttk.Frame(content)
        header.pack(fill='x', pady=10)
        user_info = f"👤 {self.current_user['name']} ({self.current_user['role'].upper()}) - Campus: {self.current_user['campus']}" # type: ignore
        ttk.Label(header, text=user_info, font=('Arial',12,'bold')).pack(side='left')
        ttk.Button(header, text="🚪 Sair", command=self.show_welcome_screen).pack(side='right')

        # Botões do menu baseados no tipo de usuário
        role_val = self.current_user.get('role','student') # type: ignore
        
        buttons = [
            ("📊 Disciplinas", self.show_disciplines),
            ("📚 Materiais", self.show_materials),
            ("📈 Gráficos", self.show_charts),
            ("🎯 Atividades", self.show_activities),
            ("👥 Alunos", self.show_students),
            ("🏫 Turmas", self.show_turmas),
            ("🤖 IA - Assistente", self.show_ai_assistant)
        ]
        
        if role_val in ('teacher','professor','admin'):
            buttons.append(("💯 Lançar Notas", self.show_grade_entry))
            buttons.append(("📋 Frequência", self.show_frequencia))
        
        if role_val == 'admin':
            buttons.append(("👑 Painel Admin", self.show_admin_panel))
        else:
            buttons.append(("👤 Meu Perfil", self.show_profile))

        # Criar botões no sidebar
        for text, cmd in buttons:
            ttk.Button(sidebar, text=text, command=cmd, width=15).pack(pady=5)

        # Área de conteúdo dinâmico
        self.content_area = ttk.Frame(content)
        self.content_area.pack(fill='both', expand=True, pady=20)
        
        # Exibe disciplinas por padrão
        self.show_disciplines()

    def show_admin_panel(self):
        """Painel de administração completo"""
        self.clear_content()
        
        main_frame = ttk.Frame(self.content_area)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="👑 PAINEL DE ADMINISTRAÇÃO", 
                 font=('Arial', 16, 'bold'), foreground='red').pack(pady=20)
        
        # Abas para diferentes funcionalidades administrativas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: Gerenciar Usuários
        users_frame = ttk.Frame(notebook, padding=10)
        notebook.add(users_frame, text="👥 Gerenciar Usuários")
        
        # Aba 2: Relatórios e Estatísticas
        reports_frame = ttk.Frame(notebook, padding=10)
        notebook.add(reports_frame, text="📊 Relatórios")
        
        # Aba 3: Exportar Dados
        export_frame = ttk.Frame(notebook, padding=10)
        notebook.add(export_frame, text="📤 Exportar Dados")
        
        # Carregar dados
        self.load_admin_data(users_frame, reports_frame, export_frame)

    def load_admin_data(self, users_frame, reports_frame, export_frame):
        """Carrega dados para o painel administrativo"""
        
        # ===== ABA USUÁRIOS =====
        ttk.Label(users_frame, text="GERENCIAMENTO DE USUÁRIOS", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Lista de usuários
        users = self.load_json("users")
        
        # Frame com scroll para lista de usuários
        list_container = ttk.Frame(users_frame)
        list_container.pack(fill='both', expand=True, pady=10)
        
        # Treeview para exibir usuários
        columns = ('ID', 'Nome', 'Email', 'Tipo', 'Campus')
        tree = ttk.Treeview(list_container, columns=columns, show='headings', height=15)
        
        # Definir cabeçalhos
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Adicionar usuários à treeview
        for user in users:
            tree.insert('', 'end', values=(
                user.get('id'),
                user.get('name'),
                user.get('email'),
                user.get('role'),
                user.get('campus')
            ))
        
        # Scrollbar para a treeview
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame de botões de ação
        action_frame = ttk.Frame(users_frame)
        action_frame.pack(fill='x', pady=10)
        
        def editar_usuario():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione um usuário para editar!")
                return
                
            user_data = tree.item(selected)['values']
            self.editar_usuario_admin(user_data)
        
        def redefinir_senha():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione um usuário!")
                return
                
            user_data = tree.item(selected)['values']
            self.redefinir_senha_admin(user_data)
        
        def excluir_usuario():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione um usuário para excluir!")
                return
                
            user_data = tree.item(selected)['values']
            self.excluir_usuario_admin(user_data, tree)
        
        def atualizar_lista():
            for item in tree.get_children():
                tree.delete(item)
            users = self.load_json("users")
            for user in users:
                tree.insert('', 'end', values=(
                    user.get('id'),
                    user.get('name'),
                    user.get('email'),
                    user.get('role'),
                    user.get('campus')
                ))
        
        ttk.Button(action_frame, text="✏️ Editar Usuário", command=editar_usuario).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🔑 Redefinir Senha", command=redefinir_senha).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🗑️ Excluir Usuário", command=excluir_usuario).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🔄 Atualizar Lista", command=atualizar_lista).pack(side=tk.LEFT, padx=5)
        
        # ===== ABA RELATÓRIOS =====
        ttk.Label(reports_frame, text="RELATÓRIOS E ESTATÍSTICAS", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Estatísticas gerais
        stats_frame = ttk.LabelFrame(reports_frame, text="Estatísticas do Sistema", padding=10)
        stats_frame.pack(fill='x', pady=10)
        
        users = self.load_json("users")
        students = self.load_json("students")
        turmas = self.load_json("turmas")
        activities = self.load_json("activities")
        quiz_results = self.load_json("quiz_results")
        
        total_users = len(users)
        total_students = len([u for u in users if u.get('role') in ['student', 'aluno']])
        total_teachers = len([u for u in users if u.get('role') in ['teacher', 'professor']])
        total_admins = len([u for u in users if u.get('role') == 'admin'])
        total_turmas = len(turmas)
        total_activities = len(activities)
        total_quizzes = len(quiz_results)
        
        stats_text = f"""
        👥 Total de Usuários: {total_users}
        🎓 Alunos: {total_students}
        👨‍🏫 Professores: {total_teachers}
        👑 Administradores: {total_admins}
        🏫 Turmas: {total_turmas}
        📚 Atividades: {total_activities}
        🧩 Quizzes Realizados: {total_quizzes}
        """
        
        ttk.Label(stats_frame, text=stats_text, justify=tk.LEFT).pack(anchor='w')
        
        # Desempenho dos alunos
        if students:
            performance_frame = ttk.LabelFrame(reports_frame, text="Desempenho dos Alunos", padding=10)
            performance_frame.pack(fill='x', pady=10)
            
            # Calcular estatísticas de desempenho
            medias = []
            for student in students:
                np1 = student.get('np1', 0)
                np2 = student.get('np2', 0)
                pim = student.get('pim', 0)
                media = (np1 * 40 + np2 * 40 + pim * 20) / 100
                medias.append(media)
            
            if medias:
                media_geral = sum(medias) / len(medias)
                aprovados = len([m for m in medias if m >= 7])
                reprovados = len([m for m in medias if m < 7])
                maior_nota = max(medias)
                menor_nota = min(medias)
                
                performance_text = f"""
                📊 Média Geral: {media_geral:.2f}
                ✅ Aprovados: {aprovados}
                ❌ Reprovados: {reprovados}
                🏆 Maior Nota: {maior_nota:.2f}
                📉 Menor Nota: {menor_nota:.2f}
                📈 Taxa de Aprovação: {(aprovados/len(medias))*100:.1f}%
                """
                
                ttk.Label(performance_frame, text=performance_text, justify=tk.LEFT).pack(anchor='w')
        
        # ===== ABA EXPORTAÇÃO =====
        ttk.Label(export_frame, text="EXPORTAR DADOS DO SISTEMA", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        export_options_frame = ttk.Frame(export_frame)
        export_options_frame.pack(fill='x', pady=20)
        
        def exportar_json():
            """Exporta todos os dados para arquivo JSON"""
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Exportar dados como JSON"
            )
            if filename:
                try:
                    all_data = {
                        "users": self.load_json("users"),
                        "students": self.load_json("students"),
                        "turmas": self.load_json("turmas"),
                        "disciplines": self.load_json("disciplines"),
                        "activities": self.load_json("activities"),
                        "quiz_results": self.load_json("quiz_results"),
                        "frequencia": self.load_json("frequencia"),
                        "files": self.load_json("files"),
                        "export_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "exported_by": self.current_user.get('name') # type: ignore
                    }
                    
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(all_data, f, indent=2, ensure_ascii=False)
                    
                    messagebox.showinfo("Sucesso", f"Dados exportados com sucesso para:\n{filename}")
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao exportar dados: {str(e)}")
        
        def exportar_relatorio_txt():
            """Exporta relatório em formato TXT"""
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Exportar relatório como TXT"
            )
            if filename:
                try:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write("RELATÓRIO DO SISTEMA PIM UNIP\n")
                        f.write("=" * 50 + "\n")
                        f.write(f"Data de exportação: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                        f.write(f"Exportado por: {self.current_user.get('name')}\n") # type: ignore
                        f.write("\n")
                        
                        # Estatísticas
                        users = self.load_json("users")
                        students_data = self.load_json("students")
                        turmas = self.load_json("turmas")
                        
                        f.write("ESTATÍSTICAS GERAIS:\n")
                        f.write(f"Total de usuários: {len(users)}\n")
                        f.write(f"Total de turmas: {len(turmas)}\n")
                        f.write(f"Total de alunos com notas: {len(students_data)}\n")
                        f.write("\n")
                        
                        # Lista de usuários
                        f.write("LISTA DE USUÁRIOS:\n")
                        f.write("-" * 30 + "\n")
                        for user in users:
                            f.write(f"ID: {user.get('id')} | Nome: {user.get('name')} | Email: {user.get('email')} | Tipo: {user.get('role')}\n")
                        
                        f.write("\nDESEMPENHO DOS ALUNOS:\n")
                        f.write("-" * 30 + "\n")
                        for student in students_data:
                            np1 = student.get('np1', 0)
                            np2 = student.get('np2', 0)
                            pim = student.get('pim', 0)
                            media = (np1 * 40 + np2 * 40 + pim * 20) / 100
                            status = "Aprovado" if media >= 7 else "Reprovado"
                            f.write(f"{student.get('nome')}: NP1={np1}, NP2={np2}, PIM={pim}, Média={media:.2f} ({status})\n")
                    
                    messagebox.showinfo("Sucesso", f"Relatório exportado com sucesso para:\n{filename}")
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao exportar relatório: {str(e)}")
        
        ttk.Button(export_options_frame, text="📊 Exportar JSON Completo", 
                  command=exportar_json, width=25).pack(pady=10)
        ttk.Button(export_options_frame, text="📝 Exportar Relatório TXT", 
                  command=exportar_relatorio_txt, width=25).pack(pady=10)

    def editar_usuario_admin(self, user_data):
        """Edita usuário selecionado"""
        edit_window = tk.Toplevel(self.root)
        edit_window.title(f"Editar Usuário: {user_data[1]}")
        edit_window.geometry("400x300")
        
        main_frame = ttk.Frame(edit_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text="✏️ EDITAR USUÁRIO", font=('Arial', 12, 'bold')).pack(pady=10)
        
        ttk.Label(main_frame, text="Nome:").pack(anchor='w', pady=5)
        name_entry = ttk.Entry(main_frame, width=30)
        name_entry.insert(0, user_data[1])
        name_entry.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Email:").pack(anchor='w', pady=5)
        email_entry = ttk.Entry(main_frame, width=30)
        email_entry.insert(0, user_data[2])
        email_entry.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Tipo:").pack(anchor='w', pady=5)
        role_combo = ttk.Combobox(main_frame, values=['student', 'teacher', 'admin'], state="readonly")
        role_combo.set(user_data[3])
        role_combo.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Campus:").pack(anchor='w', pady=5)
        campus_combo = ttk.Combobox(main_frame, values=['Tatuape', 'Marques', 'Norte'], state="readonly")
        campus_combo.set(user_data[4])
        campus_combo.pack(fill='x', pady=5)
        
        def salvar_alteracoes():
            users = self.load_json("users")
            for user in users:
                if user.get('id') == user_data[0]:
                    user['name'] = name_entry.get().strip()
                    user['email'] = email_entry.get().strip().lower()
                    user['role'] = role_combo.get()
                    user['campus'] = campus_combo.get()
                    break
            
            self.save_json("users", users)
            messagebox.showinfo("Sucesso", "Usuário atualizado com sucesso!")
            edit_window.destroy()
            self.show_admin_panel()
        
        ttk.Button(main_frame, text="💾 Salvar Alterações", command=salvar_alteracoes).pack(pady=20)

    def redefinir_senha_admin(self, user_data):
        """Redefine senha do usuário selecionado"""
        password_window = tk.Toplevel(self.root)
        password_window.title(f"Redefinir Senha: {user_data[1]}")
        password_window.geometry("400x200")
        
        main_frame = ttk.Frame(password_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text="🔑 REDEFINIR SENHA", font=('Arial', 12, 'bold')).pack(pady=10)
        
        ttk.Label(main_frame, text="Nova Senha:").pack(anchor='w', pady=5)
        password_entry = ttk.Entry(main_frame, width=30, show="*")
        password_entry.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Confirmar Senha:").pack(anchor='w', pady=5)
        confirm_entry = ttk.Entry(main_frame, width=30, show="*")
        confirm_entry.pack(fill='x', pady=5)
        
        def redefinir_senha():
            nova_senha = password_entry.get().strip()
            confirmacao = confirm_entry.get().strip()
            
            if not nova_senha:
                messagebox.showerror("Erro", "Digite uma nova senha!")
                return
                
            if nova_senha != confirmacao:
                messagebox.showerror("Erro", "As senhas não coincidem!")
                return
            
            users = self.load_json("users")
            for user in users:
                if user.get('id') == user_data[0]:
                    user['password'] = self.hash_password(nova_senha)
                    break
            
            self.save_json("users", users)
            messagebox.showinfo("Sucesso", "Senha redefinida com sucesso!")
            password_window.destroy()
        
        ttk.Button(main_frame, text="🔑 Redefinir Senha", command=redefinir_senha).pack(pady=20)

    def excluir_usuario_admin(self, user_data, tree):
        """Exclui usuário selecionado"""
        if user_data[0] == self.current_user.get('id'): # type: ignore
            messagebox.showerror("Erro", "Você não pode excluir sua própria conta!")
            return
            
        resposta = messagebox.askyesno(
            "Confirmar Exclusão", 
            f"Tem certeza que deseja excluir o usuário:\n\n"
            f"Nome: {user_data[1]}\n"
            f"Email: {user_data[2]}\n"
            f"Tipo: {user_data[3]}\n\n"
            f"Esta ação não pode ser desfeita!"
        )
        
        if resposta:
            users = self.load_json("users")
            users = [u for u in users if u.get('id') != user_data[0]]
            self.save_json("users", users)
            messagebox.showinfo("Sucesso", "Usuário excluído com sucesso!")
            
            # Atualizar a treeview
            for item in tree.get_children():
                tree.delete(item)
            for user in users:
                tree.insert('', 'end', values=(
                    user.get('id'),
                    user.get('name'),
                    user.get('email'),
                    user.get('role'),
                    user.get('campus')
                ))

    def show_ai_assistant(self):
        """Exibe assistente de IA para tirar dúvidas sobre a plataforma"""
        self.clear_content()
        
        main_frame = ttk.Frame(self.content_area)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Cabeçalho
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 20))
        
        ttk.Label(header_frame, 
                 text="🤖 ASSISTENTE VIRTUAL PIM UNIP", 
                 font=('Arial', 16, 'bold')).pack(side='left')
        
        ttk.Label(header_frame, 
                 text="Tire suas dúvidas sobre a plataforma!",
                 font=('Arial', 10)).pack(side='left', padx=(10, 0))
        
        # Área principal com perguntas frequentes e chat
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True)
        
        # Coluna da esquerda - Perguntas Frequentes
        faq_frame = ttk.LabelFrame(content_frame, text="📋 PERGUNTAS FREQUENTES", padding=15)
        faq_frame.pack(side='left', fill='y', padx=(0, 10))
        
        # Lista de perguntas frequentes
        faq_questions = [
            "Como lançar notas dos alunos?",
            "Como criar uma nova turma?",
            "Como adicionar alunos a uma turma?",
            "Como registrar frequência?",
            "Como fazer upload de materiais?",
            "Como criar atividades?",
            "Como os alunos fazem quizzes?",
            "Como visualizar gráficos de desempenho?",
            "Como editar meu perfil?",
            "Como funciona o cálculo da média?"
        ]
        
        for i, question in enumerate(faq_questions):
            btn = ttk.Button(faq_frame, 
                           text=f"• {question}",
                           command=lambda q=question: self.ask_ai_question(q),
                           width=30)
            btn.pack(pady=2, anchor='w')
        
        # Coluna da direita - Chat com IA
        chat_frame = ttk.LabelFrame(content_frame, text="💬 CHAT COM A IA", padding=15)
        chat_frame.pack(side='right', fill='both', expand=True)
        
        # Área de conversação
        self.chat_display = scrolledtext.ScrolledText(chat_frame, 
                                                    height=20, 
                                                    width=60,
                                                    font=('Arial', 10),
                                                    wrap=tk.WORD,
                                                    state='disabled')
        self.chat_display.pack(fill='both', expand=True, pady=(0, 10))
        
        # Frame de entrada
        input_frame = ttk.Frame(chat_frame)
        input_frame.pack(fill='x')
        
        self.user_input = ttk.Entry(input_frame, font=('Arial', 10))
        self.user_input.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.user_input.bind('<Return>', lambda e: self.process_ai_question())
        
        ttk.Button(input_frame, 
                  text="Enviar", 
                  command=self.process_ai_question).pack(side='right')
        
        # Adicionar mensagem de boas-vindas
        self.add_ai_message("Olá! Sou seu assistente virtual do PIM UNIP. Como posso ajudá-lo hoje? Pode fazer perguntas sobre como usar a plataforma, lançar notas, criar turmas, etc.")

    def add_ai_message(self, message, is_user=False):
        """Adiciona mensagem ao chat da IA"""
        self.chat_display.config(state='normal')
        
        if is_user:
            self.chat_display.insert(tk.END, f"👤 Você: {message}\n\n", 'user')
        else:
            self.chat_display.insert(tk.END, f"🤖 Assistente: {message}\n\n", 'ai')
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
        
        # Configurar tags para estilos diferentes
        self.chat_display.tag_config('user', foreground='blue', font=('Arial', 10, 'bold'))
        self.chat_display.tag_config('ai', foreground='green', font=('Arial', 10))

    def ask_ai_question(self, question):
        """Processa pergunta clicada das FAQs"""
        self.user_input.delete(0, tk.END)
        self.user_input.insert(0, question)
        self.process_ai_question()

    def process_ai_question(self):
        """Processa a pergunta do usuário para a IA"""
        question = self.user_input.get().strip()
        if not question:
            return
        
        # Adicionar pergunta do usuário ao chat
        self.add_ai_message(question, is_user=True)
        self.user_input.delete(0, tk.END)
        
        # Simular processamento
        self.user_input.config(state='disabled')
        
        # Processar em uma thread separada para não travar a interface
        threading.Thread(target=self.generate_ai_response, args=(question,), daemon=True).start()

    def generate_ai_response(self, question):
        """Gera resposta da IA baseada nas perguntas frequentes"""
        # Simular delay de processamento
        self.root.after(1000, lambda: self.show_typing_indicator())
        
        # Buscar resposta apropriada
        response = self.get_ai_response(question)
        
        # Remover indicador de digitação e mostrar resposta
        self.root.after(2000, lambda: self.show_ai_response(response))

    def show_typing_indicator(self):
        """Mostra indicador de que a IA está digitando"""
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, "🤖 Assistente está digitando...\n", 'typing')
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
        self.chat_display.tag_config('typing', foreground='gray', font=('Arial', 9, 'italic'))

    def show_ai_response(self, response):
        """Mostra a resposta da IA"""
        # Remover indicador de digitação
        self.chat_display.config(state='normal')
        self.chat_display.delete('end-2l', 'end-1l')
        self.chat_display.config(state='disabled')
        
        # Adicionar resposta
        self.add_ai_message(response)
        self.user_input.config(state='normal')

    def get_ai_response(self, question):
        """Gera respostas da IA baseadas no conhecimento da plataforma"""
        question_lower = question.lower()
        
        # Respostas pré-definidas para perguntas comuns
        responses = {
            'lançar notas': """
📊 **COMO LANÇAR NOTAS DOS ALUNOS:**

1. Vá no menu "💯 Lançar Notas"
2. Selecione o aluno na lista dropdown
3. Preencha as notas:
   - NP1 (peso 40%)
   - NP2 (peso 40%) 
   - PIM (peso 20%)
4. A média será calculada automaticamente: (NP1×40 + NP2×40 + PIM×20) ÷ 100
5. Clique em "💾 Salvar Notas"

📈 **A média mínima para aprovação é 7.0**
            """,
            
            'criar turma': """
🏫 **COMO CRIAR UMA NOVA TURMA:**

1. Acesse "🏫 Turmas" no menu
2. Clique em "➕ Nova Turma"
3. Preencha os dados:
   - Código da turma (ex: T01)
   - Disciplina
   - Professor responsável
4. Clique em "💾 Salvar Turma"
5. Para adicionar alunos, clique em "👥 Gerenciar Alunos"

👥 **Dica:** Você pode adicionar alunos existentes à turma após criá-la.
            """,
            
            'adicionar alunos': """
👥 **COMO ADICIONAR ALUNOS A UMA TURMA:**

1. Vá em "🏫 Turmas"
2. Clique em "👥 Gerenciar Alunos" na turma desejada
3. Selecione um aluno na lista dropdown
4. Clique em "➕ Adicionar"
5. Repita para outros alunos

📝 **Nota:** Os alunos precisam estar cadastrados no sistema primeiro.
            """,
            
            'frequência': """
📋 **COMO REGISTRAR FREQUÊNCIA:**

1. Acesse "📋 Frequência" no menu
2. Selecione a turma desejada
3. Clique em "📝 Registrar Frequência"
4. Marque os alunos presentes
5. Clique em "💾 Salvar Frequência"

✅ **A frequência é calculada automaticamente:**
   - ✅ Presença acima de 75%: Aprovado
   - ⚠️ Entre 50-75%: Atenção
   - ❌ Abaixo de 50%: Reprovado
            """,
            
            'upload materiais': """
📚 **COMO FAZER UPLOAD DE MATERIAIS:**

1. Vá em "📚 Materiais"
2. Clique em "📤 Upload Material"
3. Selecione o arquivo (PDF, Word, Imagens, etc.)
4. O material será disponibilizado para todos os alunos

📁 **Formatos suportados:** PDF, DOCX, TXT, JPG, PNG
            """,
            
            'criar atividades': """
🎯 **COMO CRIAR ATIVIDADES:**

1. Acesse "🎯 Atividades"
2. Clique em "➕ Nova Atividade" 
3. Preencha:
   - Título da atividade
   - Disciplina
   - Descrição detalhada
   - Data de entrega
   - (Opcional) Anexar arquivo
4. Clique em "💾 Salvar Atividade"

📅 **As atividades ficam visíveis para os alunos da turma.**
            """,
            
            'quizzes': """
🧩 **SOBRE OS QUIZZES:**

**Para Professores:**
- As questões estão pré-cadastradas nas disciplinas
- Os alunos podem fazer quizzes automaticamente
- Os resultados são salvos e podem ser visualizados

**Para Alunos:**
1. Vá em "📊 Disciplinas" 
2. Clique em "🧩 Fazer Quiz" em qualquer disciplina
3. Responda as perguntas
4. Veja seu resultado ao final

📊 **Os quizzes ajudam no aprendizado e revisão do conteúdo.**
            """,
            
            'gráficos': """
📈 **SOBRE OS GRÁFICOS DE DESEMPENHO:**

1. Acesse "📈 Gráficos" no menu
2. Visualize:
   - 📊 Gráfico de barras com médias dos alunos
   - 🥧 Gráfico de pizza com distribuição de aprovados/reprovados

🎯 **Os gráficos mostram:**
   - Médias individuais dos alunos
   - Status (Aprovado/Reprovado)
   - Comparação entre alunos
   - Percentual de aprovação da turma
            """,
            
            'perfil': """
👤 **COMO EDITAR MEU PERFIL:**

1. Clique em "👤 Meu Perfil" no menu
2. Edite os campos:
   - Nome
   - Email  
   - Campus
   - Senha (opcional)
3. Clique em "💾 Salvar Alterações"

🔒 **Segurança:** Sua senha é criptografada no sistema.
            """,
            
            'cálculo da média': """
🧮 **COMO FUNCIONA O CÁLCULO DA MÉDIA:**

A média final é calculada pela fórmula:

**MÉDIA = (NP1 × 40 + NP2 × 40 + PIM × 20) ÷ 100**

Onde:
- NP1: Nota da 1ª avaliação (peso 40%)
- NP2: Nota da 2ª avaliação (peso 40%) 
- PIM: Projeto Integrado Multidisciplinar (peso 20%)

📊 **Critério de aprovação:**
- Média ≥ 7.0: ✅ Aprovado
- Média < 7.0: ❌ Reprovado
            """
        }
        
        # Buscar resposta mais relevante
        for key, response in responses.items():
            if key in question_lower:
                return response
        
        # Resposta padrão para perguntas não reconhecidas
        default_responses = [
            "Entendi sua pergunta! Posso ajudá-lo com dúvidas sobre: lançar notas, criar turmas, registrar frequência, upload de materiais, criar atividades, quizzes, gráficos de desempenho, editar perfil ou cálculo de médias. Qual destes tópicos é sua dúvida?",
            
            "Ótima pergunta! Sou especializado em ajudar com o uso da plataforma PIM UNIP. Posso explicar sobre como lançar notas dos alunos, gerenciar turmas, registrar frequência, ou qualquer outra funcionalidade. Pode ser mais específico?",
            
            "Compreendo sua dúvida. Para melhor atendê-lo, poderia reformular sua pergunta? Posso ajudar com: gestão de notas, turmas, frequência, materiais, atividades, quizzes e relatórios da plataforma.",
            
            "Interessante! Como assistente virtual do PIM UNIP, posso orientá-lo sobre todas as funcionalidades da plataforma. Você tem alguma dúvida específica sobre lançamento de notas, criação de turmas ou outro aspecto?"
        ]
        
        return random.choice(default_responses)

  
    def show_materials(self):
        """Exibe materiais didáticos - CORRIGIDO: Upload visível para professores"""
        self.clear_content()
        ttk.Label(self.content_area, text="📚 MATERIAIS DIDÁTICOS", font=('Arial',14,'bold')).pack(pady=20)
        
        role_val = self.current_user.get('role','student') # type: ignore
        
        # CORREÇÃO: Botão de upload visível para professores
        if role_val in ('teacher','professor','admin'):
            upload_frame = ttk.Frame(self.content_area)
            upload_frame.pack(pady=10)
            ttk.Button(upload_frame, text="📤 Upload Material", command=self.upload_material, width=20).pack()
        
        # Lista de materiais
        files = self.load_json("files")
        list_frame = ttk.LabelFrame(self.content_area, text='Materiais Disponíveis', padding=10)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        if not files:
            ttk.Label(list_frame, text='Nenhum material disponível').pack(pady=20)
        else:
            for f in files:
                frame = ttk.Frame(list_frame)
                frame.pack(fill='x', pady=5)
                nome = f.get('nome','<sem nome>')
                uploaded_by = f.get('uploaded_by','Desconhecido')
                data = f.get('data','')
                ttk.Label(frame, text=f"{nome} - Enviado por: {uploaded_by} em {data}").pack(side='left')
                
                def abrir(path=f.get('path')):
                    if path and os.path.exists(path):
                        try:
                            if os.name == 'nt': 
                                os.startfile(path)
                            else:
                                import subprocess
                                subprocess.Popen(['xdg-open', path])
                        except Exception as e:
                            messagebox.showerror('Erro', f'Não foi possível abrir o arquivo: {e}')
                    else:
                        messagebox.showwarning('Aviso', 'Arquivo não encontrado no disco.')
                
                ttk.Button(frame, text='Abrir', width=8, command=abrir).pack(side='right')

    def upload_material(self):
        """Faz upload de material - CORRIGIDO"""
        filename = filedialog.askopenfilename(
            title="Selecionar material", 
            filetypes=[("PDF","*.pdf"),("Documentos","*.docx *.txt"),("Imagens","*.jpg *.png"),("Todos","*.*")]
        )
        if filename:
            files = self.load_json("files")
            new_file = {
                "id": max([f.get('id', 0) for f in files] + [0]) + 1,
                "nome": os.path.basename(filename), 
                "tipo": "material", 
                "uploaded_by": self.current_user.get('name','Desconhecido'), # type: ignore
                "data": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), 
                "path": filename
            }
            files.append(new_file)
            self.save_json("files", files)
            messagebox.showinfo("Sucesso", f"Material '{new_file['nome']}' cadastrado!")
            self.show_materials()

    def show_grade_entry(self):
        """Interface para lançamento de notas - CORRIGIDO: Agora funciona"""
        self.clear_content()
        ttk.Label(self.content_area, text="💯 LANÇAR NOTAS", font=('Arial',14,'bold')).pack(pady=20)
        
        students = self.load_json("students")
        users = self.load_json("users")
        student_users = [u for u in users if u.get('role') in ['student', 'aluno']]
        
        if not student_users:
            ttk.Label(self.content_area, text="Nenhum aluno cadastrado.").pack(pady=20)
            return
        
        # Frame para seleção do aluno
        selection_frame = ttk.LabelFrame(self.content_area, text="Selecionar Aluno", padding=10)
        selection_frame.pack(fill='x', padx=20, pady=10)
        
        aluno_var = tk.StringVar()
        aluno_combo = ttk.Combobox(selection_frame, textvariable=aluno_var, state="readonly")
        aluno_combo['values'] = [s.get('name', '') for s in student_users]
        aluno_combo.set("Selecione um aluno")
        aluno_combo.pack(fill='x', pady=5)
        
        # Frame para entrada de notas
        grades_frame = ttk.LabelFrame(self.content_area, text="Notas do Aluno", padding=10)
        grades_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(grades_frame, text="NP1:").grid(row=0, column=0, sticky='w', pady=5)
        np1_entry = ttk.Entry(grades_frame)
        np1_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(grades_frame, text="NP2:").grid(row=1, column=0, sticky='w', pady=5)
        np2_entry = ttk.Entry(grades_frame)
        np2_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(grades_frame, text="PIM:").grid(row=2, column=0, sticky='w', pady=5)
        pim_entry = ttk.Entry(grades_frame)
        pim_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Frame para mostrar média calculada
        result_frame = ttk.LabelFrame(self.content_area, text="Resultado", padding=10)
        result_frame.pack(fill='x', padx=20, pady=10)
        
        media_label = ttk.Label(result_frame, text="Média: --", font=('Arial', 11))
        media_label.pack(anchor='w')
        
        status_label = ttk.Label(result_frame, text="Status: --", font=('Arial', 11, 'bold'))
        status_label.pack(anchor='w')
        
        def calcular_media():
            """Calcula média CORRETA: (NP1*40 + NP2*40 + PIM*20) / 100"""
            try:
                np1 = float(np1_entry.get() or 0)
                np2 = float(np2_entry.get() or 0)
                pim = float(pim_entry.get() or 0)
                
                # CORREÇÃO: Cálculo correto da média
                media = (np1 * 40 + np2 * 40 + pim * 20) / 100
                status = "Aprovado" if media >= 7 else "Reprovado"
                
                media_label.config(text=f"Média: {media:.2f}")
                status_label.config(text=f"Status: {status}", 
                                  foreground="green" if status == "Aprovado" else "red")
            except ValueError:
                media_label.config(text="Média: --")
                status_label.config(text="Status: --")
        
        def carregar_notas():
            """Carrega notas do aluno selecionado"""
            aluno_nome = aluno_var.get()
            if not aluno_nome or aluno_nome == "Selecione um aluno":
                return
                
            # Buscar aluno em students.json
            student_data = None
            for student in students:
                if student.get('nome') == aluno_nome:
                    student_data = student
                    break
            
            # Se não encontrou, criar novo registro
            if not student_data:
                # Encontrar email do aluno
                aluno_email = None
                for user in student_users:
                    if user.get('name') == aluno_nome:
                        aluno_email = user.get('email')
                        break
                
                if aluno_email:
                    student_data = {
                        "id": max([s.get('id', 0) for s in students] + [0]) + 1,
                        "nome": aluno_nome,
                        "email": aluno_email,
                        "np1": 0,
                        "np2": 0,
                        "pim": 0,
                        "turma": "T01"
                    }
                    students.append(student_data)
                    self.save_json("students", students)
            
            if student_data:
                np1_entry.delete(0, tk.END)
                np2_entry.delete(0, tk.END)
                pim_entry.delete(0, tk.END)
                
                np1_entry.insert(0, str(student_data.get('np1', '0')))
                np2_entry.insert(0, str(student_data.get('np2', '0')))
                pim_entry.insert(0, str(student_data.get('pim', '0')))
                calcular_media()
        
        def salvar_notas():
            """Salva notas do aluno"""
            aluno_nome = aluno_var.get()
            if not aluno_nome or aluno_nome == "Selecione um aluno":
                messagebox.showerror("Erro", "Selecione um aluno!")
                return
            
            try:
                np1 = float(np1_entry.get() or 0)
                np2 = float(np2_entry.get() or 0)
                pim = float(pim_entry.get() or 0)
            except ValueError:
                messagebox.showerror("Erro", "Digite valores numéricos válidos!")
                return
            
            # Atualizar notas do aluno
            student_encontrado = False
            for student in students:
                if student.get('nome') == aluno_nome:
                    student['np1'] = np1
                    student['np2'] = np2
                    student['pim'] = pim
                    student_encontrado = True
                    break
            
            # Se não encontrou, criar novo registro
            if not student_encontrado:
                # Encontrar email do aluno
                aluno_email = None
                for user in student_users:
                    if user.get('name') == aluno_nome:
                        aluno_email = user.get('email')
                        break
                
                if aluno_email:
                    students.append({
                        "id": max([s.get('id', 0) for s in students] + [0]) + 1,
                        "nome": aluno_nome,
                        "email": aluno_email,
                        "np1": np1,
                        "np2": np2,
                        "pim": pim,
                        "turma": "T01"
                    })
            
            self.save_json("students", students)
            messagebox.showinfo("Sucesso", f"Notas de {aluno_nome} atualizadas com sucesso!")
            calcular_media()
        
        # Botões
        btn_frame = ttk.Frame(self.content_area)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="📥 Carregar Notas", command=carregar_notas).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📊 Calcular Média", command=calcular_media).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="💾 Salvar Notas", command=salvar_notas).pack(side='left', padx=5)
        
        # Atualizar automaticamente quando dados mudarem
        np1_entry.bind('<KeyRelease>', lambda e: calcular_media())
        np2_entry.bind('<KeyRelease>', lambda e: calcular_media())
        pim_entry.bind('<KeyRelease>', lambda e: calcular_media())
        
        # Carregar notas automaticamente quando selecionar aluno
        aluno_combo.bind('<<ComboboxSelected>>', lambda e: carregar_notas())

    def show_grades(self):
        """Exibe notas do aluno - CORRIGIDO: Cálculo correto da média"""
        self.clear_content()
        ttk.Label(self.content_area, text="📝 MINHAS NOTAS", font=('Arial',14,'bold')).pack(pady=20)
        
        students = self.load_json("students")
        student_name = self.current_user.get('name', '') # type: ignore
        student_data = None
        
        for s in students:
            if s.get('nome') == student_name:
                student_data = s
                break
        
        if student_data:
            np1 = student_data.get('np1', 0)
            np2 = student_data.get('np2', 0)
            pim = student_data.get('pim', 0)
            
            # CORREÇÃO: Cálculo correto da média
            media = (np1 * 40 + np2 * 40 + pim * 20) / 100
            status = "Aprovado" if media >= 7 else "Reprovado"
            
            # Mostrar notas em labels
            info_frame = ttk.LabelFrame(self.content_area, text="Suas Notas", padding=20)
            info_frame.pack(fill='x', padx=20, pady=10)
            
            ttk.Label(info_frame, text=f"NP1: {np1}", font=('Arial', 12)).pack(anchor='w', pady=5)
            ttk.Label(info_frame, text=f"NP2: {np2}", font=('Arial', 12)).pack(anchor='w', pady=5)
            ttk.Label(info_frame, text=f"PIM: {pim}", font=('Arial', 12)).pack(anchor='w', pady=5)
            ttk.Label(info_frame, text=f"Média Final: {media:.2f}", font=('Arial', 12, 'bold')).pack(anchor='w', pady=5)
            ttk.Label(info_frame, text=f"Status: {status}", 
                     font=('Arial', 12, 'bold'),
                     foreground="green" if status == "Aprovado" else "red").pack(anchor='w', pady=5)
        else:
            ttk.Label(self.content_area, text="Nenhuma nota encontrada para seu usuário.").pack(pady=20)

    def show_charts(self):
        """Exibe gráficos de desempenho - CORRIGIDO: Gráficos funcionando"""
        self.clear_content()
        ttk.Label(self.content_area, text="📈 GRÁFICOS DE DESEMPENHO", font=('Arial',14,'bold')).pack(pady=20)
        
        students = self.load_json("students")
        if not students:
            ttk.Label(self.content_area, text="Nenhum dado disponível").pack()
            return
        
        # Calcular médias e status
        medias = []
        status_count = {"Aprovado": 0, "Reprovado": 0}
        nomes = []
        
        for student in students:
            np1 = student.get('np1', 0)
            np2 = student.get('np2', 0)
            pim = student.get('pim', 0)
            
            # CORREÇÃO: Cálculo correto da média
            media = (np1 * 40 + np2 * 40 + pim * 20) / 100
            medias.append(media)
            nomes.append(student.get('nome', f"Aluno {len(nomes)+1}"))
            status = "Aprovado" if media >= 7 else "Reprovado"
            status_count[status] += 1
        
        # Criar gráficos
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Gráfico 1: Médias dos alunos
        colors = ['green' if m >= 7 else 'red' for m in medias]
        bars = ax1.bar(nomes, medias, color=colors)
        ax1.set_title("Médias dos Alunos")
        ax1.set_ylabel("Média")
        ax1.set_xlabel("Alunos")
        ax1.tick_params(axis='x', rotation=45)
        ax1.axhline(y=7, color='red', linestyle='--', label='Mínimo para aprovação')
        ax1.legend()
        
        # Adicionar valores nas barras
        for bar, media in zip(bars, medias):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{media:.1f}', ha='center', va='bottom')
        
        # Gráfico 2: Distribuição de status
        labels = ['Aprovados', 'Reprovados']
        sizes = [status_count['Aprovado'], status_count['Reprovado']]
        colors_pie = ['green', 'red']
        ax2.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors_pie, startangle=90)
        ax2.set_title("Distribuição de Status")
        
        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, self.content_area)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=20, pady=10)

    def show_frequencia(self):
        """Exibe relatório de frequência - CORRIGIDO: Agora mostra alunos"""
        self.clear_content()
        ttk.Label(self.content_area, text="📋 RELATÓRIO DE FREQUÊNCIA", font=('Arial',14,'bold')).pack(pady=20)
        
        # Para professores, mostrar apenas suas turmas
        if self.current_user.get('role') == 'teacher':# type: ignore
            turmas = [t for t in self.load_json("turmas") if t.get('professor') == self.current_user.get('name')] # type: ignore
        else:  # Admin vê todas
            turmas = self.load_json("turmas")
        
        if not turmas:
            ttk.Label(self.content_area, text="Nenhuma turma encontrada.").pack(pady=20)
            return
        
        # Seletor de turma
        selecao_frame = ttk.LabelFrame(self.content_area, text="Selecionar Turma", padding=10)
        selecao_frame.pack(fill='x', padx=20, pady=10)
        
        turma_var = tk.StringVar()
        turma_combo = ttk.Combobox(selecao_frame, textvariable=turma_var, state="readonly")
        turma_combo['values'] = [f"{t.get('codigo', '')} - {t.get('disciplina', '')}" for t in turmas]
        turma_combo.set("Selecione uma turma")
        turma_combo.pack(fill='x', pady=5)
        
        # Botão para registrar frequência
        if self.current_user.get('role') in ['teacher', 'admin']:# type: ignore
            def registrar_frequencia():
                selected = turma_combo.get()
                if not selected or selected == "Selecione uma turma":
                    messagebox.showwarning("Aviso", "Selecione uma turma!")
                    return
                codigo_turma = selected.split(' - ')[0]
                turma_selecionada = next((t for t in turmas if t.get('codigo') == codigo_turma), None)
                if turma_selecionada:
                    self.registrar_frequencia_turma(turma_selecionada)
            
            ttk.Button(selecao_frame, text="📝 Registrar Frequência", command=registrar_frequencia).pack(pady=5)
        
        # Área de resultados
        resultado_frame = ttk.LabelFrame(self.content_area, text="Resultados", padding=10)
        resultado_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        def carregar_frequencia():
            """Carrega frequência da turma selecionada"""
            for widget in resultado_frame.winfo_children():
                widget.destroy()
            
            selected = turma_combo.get()
            if not selected or selected == "Selecione uma turma":
                return
            
            codigo_turma = selected.split(' - ')[0]
            frequencia_data = self.load_json("frequencia")
            turma_frequencia = [f for f in frequencia_data if f.get('turma') == codigo_turma]
            
            # CORREÇÃO: Mostrar alunos da turma mesmo sem frequência registrada
            turma_selecionada = next((t for t in turmas if t.get('codigo') == codigo_turma), None)
            if not turma_selecionada:
                return
            
            users = self.load_json("users")
            alunos_turma = turma_selecionada.get('alunos', [])
            
            if not alunos_turma:
                ttk.Label(resultado_frame, text="Nenhum aluno nesta turma.").pack(pady=20)
                return
            
            # Agrupar por aluno
            alunos_presenca = {}
            for email in alunos_turma:
                alunos_presenca[email] = {'total': 0, 'presentes': 0}
            
            for registro in turma_frequencia:
                email = registro.get('aluno_email')
                if email in alunos_presenca:
                    alunos_presenca[email]['total'] += 1
                    if registro.get('presente'):
                        alunos_presenca[email]['presentes'] += 1
            
            # Mostrar resultados
            for email in alunos_turma:
                aluno_data = next((u for u in users if u.get('email') == email), None) # type: ignore
                if aluno_data:
                    dados = alunos_presenca[email]
                    if dados['total'] > 0:
                        percentual = (dados['presentes'] / dados['total']) * 100
                        status = "✅" if percentual >= 75 else "⚠️" if percentual >= 50 else "❌"
                        aluno_text = f"{aluno_data.get('name', '')}: {dados['presentes']}/{dados['total']} ({percentual:.1f}%) {status}"
                    else:
                        aluno_text = f"{aluno_data.get('name', '')}: Nenhum registro de frequência"
                    
                    ttk.Label(resultado_frame, text=aluno_text).pack(anchor='w', pady=2)
        
        turma_combo.bind('<<ComboboxSelected>>', lambda e: carregar_frequencia())

    def registrar_frequencia_turma(self, turma):
        """Registra frequência dos alunos da turma - CORRIGIDO"""
        freq_window = tk.Toplevel(self.root)
        freq_window.title(f"Frequência - {turma.get('codigo', '')}")# type: ignore
        freq_window.geometry("500x500")
        
        users = self.load_json("users")
        alunos_turma = turma.get('alunos', [])
        
        if not alunos_turma:
            messagebox.showinfo("Info", "Nenhum aluno nesta turma.")
            freq_window.destroy()
            return
        
        # Carregar frequência existente
        frequencia_data = self.load_json("frequencia")
        data_hoje = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Frame principal
        main_frame = ttk.Frame(freq_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text=f"Registrar Frequência - {data_hoje}", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Variáveis para checkboxes
        presenca_vars = {}
        
        for email in alunos_turma:
            aluno_data = next((u for u in users if u.get('email') == email), None)
            if aluno_data:
                aluno_frame = ttk.Frame(main_frame)
                aluno_frame.pack(fill='x', pady=2)
                
                # Verificar se já existe registro para hoje
                ja_registrado = next((f for f in frequencia_data if 
                                    f.get('aluno_email') == email and 
                                    f.get('data') == data_hoje and 
                                    f.get('turma') == turma.get('codigo')), None)
                
                var = tk.BooleanVar(value=ja_registrado.get('presente', True) if ja_registrado else True)
                presenca_vars[email] = var
                
                ttk.Checkbutton(aluno_frame, text=aluno_data.get('name', ''), variable=var).pack(side='left')
        
        def salvar_frequencia():
            """Salva registro de frequência"""
            for email, var in presenca_vars.items():
                # Verificar se já existe registro para esta data
                existe = False
                for freq in frequencia_data:
                    if (freq.get('turma') == turma.get('codigo') and 
                        freq.get('aluno_email') == email and 
                        freq.get('data') == data_hoje):
                        freq['presente'] = var.get()
                        existe = True
                        break
                
                if not existe:
                    registro = {
                        "id": max([f.get('id', 0) for f in frequencia_data] + [0]) + 1,
                        "turma": turma.get('codigo', ''),
                        "aluno_email": email,
                        "data": data_hoje,
                        "presente": var.get(),
                        "registrado_por": self.current_user.get('name', '') # type: ignore
                    }
                    frequencia_data.append(registro)
            
            self.save_json("frequencia", frequencia_data)
            messagebox.showinfo("Sucesso", "Frequência registrada com sucesso!")
            freq_window.destroy()
            self.show_frequencia()
        
        ttk.Button(main_frame, text="💾 Salvar Frequência", command=salvar_frequencia).pack(pady=20)

    def show_disciplines(self):
        """Exibe disciplinas disponíveis COM QUIZZES"""
        self.clear_content()
        ttk.Label(self.content_area, text="📊 DISCIPLINAS", font=('Arial',14,'bold')).pack(pady=20)
        disciplines = self.load_json("disciplines")
        
        for disc in disciplines:
            frame = ttk.LabelFrame(self.content_area, text=disc.get('name', 'Disciplina'), padding=10)
            frame.pack(fill='x', pady=5, padx=20)
            ttk.Label(frame, text=f"Código: {disc.get('code', '')}").pack(anchor='w')
            
            # Botão para fazer quiz
            questoes = disc.get('questoes', [])
            if questoes:
                ttk.Button(frame, text="🧩 Fazer Quiz", 
                          command=lambda d=disc: self.fazer_quiz(d)).pack(anchor='e')

    def fazer_quiz(self, disciplina):
        """Realiza quiz da disciplina - CORRIGIDO: Perguntas exibidas corretamente"""
        quiz_window = tk.Toplevel(self.root)
        quiz_window.title(f"Quiz - {disciplina.get('name', '')}")
        quiz_window.geometry("700x600")
        
        questions = disciplina.get('questoes', [])
        if not questions:
            messagebox.showinfo("Info", "Nenhuma questão disponível para este quiz.")
            quiz_window.destroy()
            return
        
        current_question = [0]
        answers = []
        score = [0]
        
        # Frame principal que será atualizado
        main_frame = ttk.Frame(quiz_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        def show_question():
            # Limpa o frame principal
            for widget in main_frame.winfo_children():
                widget.destroy()
            
            if current_question[0] >= len(questions):
                show_results()
                return
            
            question_data = questions[current_question[0]]
            
            # Número da pergunta
            ttk.Label(main_frame, 
                     text=f"Pergunta {current_question[0] + 1} de {len(questions)}", 
                     font=('Arial', 14, 'bold')).pack(pady=(0, 20))
            
            # Texto da pergunta - CORREÇÃO: Garantir que o texto aparece
            pergunta_frame = ttk.LabelFrame(main_frame, text="Pergunta", padding=15)
            pergunta_frame.pack(fill='x', pady=(0, 20))
            
            # CORREÇÃO: Usar Label normal em vez de ttk.Label para melhor compatibilidade
            pergunta_label = tk.Label(pergunta_frame, 
                                    text=question_data['pergunta'], 
                                    font=('Arial', 12, 'bold'),
                                    wraplength=600,
                                    justify='left',
                                    bg='white')
            pergunta_label.pack(anchor='w', fill='x', padx=10, pady=10)
            
            # Opções de resposta
            opcoes_frame = ttk.LabelFrame(main_frame, text="Selecione uma opção:", padding=15)
            opcoes_frame.pack(fill='both', expand=True, pady=(0, 20))
            
            var = tk.IntVar(value=-1)
            
            for idx, opcao in enumerate(question_data['opcoes']):
                opcao_frame = ttk.Frame(opcoes_frame)
                opcao_frame.pack(fill='x', pady=8, padx=10)
                
                # CORREÇÃO: Usar tk.Radiobutton em vez de ttk.Radiobutton
                rb = tk.Radiobutton(opcao_frame, 
                                  text=opcao, 
                                  variable=var, 
                                  value=idx,
                                  font=('Arial', 11),
                                  wraplength=550,
                                  justify='left',
                                  anchor='w')
                rb.pack(anchor='w', fill='x')
            
            # Botão de próxima
            def next_question():
                if var.get() == -1:
                    messagebox.showwarning("Aviso", "Selecione uma resposta antes de continuar!")
                    return
                    
                answers.append(var.get())
                if var.get() == question_data['resposta']:
                    score[0] += 1
                current_question[0] += 1
                show_question()
            
            btn_text = "Próxima Pergunta" if current_question[0] < len(questions)-1 else "Finalizar Quiz"
            ttk.Button(main_frame, 
                      text=btn_text,
                      command=next_question).pack(pady=10)
        
        def show_results():
            # Limpa o frame principal
            for widget in main_frame.winfo_children():
                widget.destroy()
            
            nota = (score[0] / len(questions)) * 10
            
            # Frame de resultados
            resultado_frame = ttk.LabelFrame(main_frame, text="🎉 Resultado do Quiz", padding=20)
            resultado_frame.pack(fill='both', expand=True, pady=20)
            
            tk.Label(resultado_frame, 
                    text="QUIZ FINALIZADO!", 
                    font=('Arial', 16, 'bold'),
                    fg='green').pack(pady=10)
            
            tk.Label(resultado_frame, 
                    text=f"Disciplina: {disciplina.get('name', '')}",
                    font=('Arial', 12)).pack(pady=5)
            
            tk.Label(resultado_frame, 
                    text=f"Acertos: {score[0]}/{len(questions)}", 
                    font=('Arial', 14, 'bold')).pack(pady=5)
            
            tk.Label(resultado_frame, 
                    text=f"Nota: {nota:.1f}", 
                    font=('Arial', 14, 'bold'),
                    fg='blue').pack(pady=5)
            
            # Status
            status = "Aprovado" if nota >= 7 else "Reprovado"
            tk.Label(resultado_frame, 
                    text=f"Status: {status}", 
                    font=('Arial', 14, 'bold'),
                    fg='green' if status == "Aprovado" else 'red').pack(pady=5)
            
            # Salvar resultado
            quiz_results = self.load_json("quiz_results")
            quiz_results.append({
                "id": max([q.get('id', 0) for q in quiz_results] + [0]) + 1,
                "student_email": self.current_user.get('email'),# type: ignore
                "student_name": self.current_user.get('name'),# type: ignore
                "disciplina": disciplina.get('name'),
                "acertos": score[0],
                "total_questoes": len(questions),
                "nota": nota,
                "data": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            })
            self.save_json("quiz_results", quiz_results)
            
            # Botões de ação
            btn_frame = ttk.Frame(resultado_frame)
            btn_frame.pack(pady=20)
            
            ttk.Button(btn_frame, 
                      text="📊 Ver Detalhes", 
                      command=lambda: self.mostrar_detalhes_quiz(answers, questions)).pack(side='left', padx=5)
            
            ttk.Button(btn_frame, 
                      text="🚪 Fechar", 
                      command=quiz_window.destroy).pack(side='left', padx=5)
        
        # Inicia o quiz
        show_question()

    def mostrar_detalhes_quiz(self, respostas, perguntas):
        """Mostra detalhes das respostas do quiz"""
        detalhes_window = tk.Toplevel(self.root)
        detalhes_window.title("Detalhes do Quiz")
        detalhes_window.geometry("600x500")
        
        main_frame = ttk.Frame(detalhes_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, 
                 text="📋 Detalhes das Respostas", 
                 font=('Arial', 14, 'bold')).pack(pady=(0, 20))
        
        # Frame com scroll
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, (pergunta, resposta_usuario) in enumerate(zip(perguntas, respostas)):
            quest_frame = ttk.LabelFrame(scrollable_frame, text=f"Pergunta {i+1}", padding=10)
            quest_frame.pack(fill='x', pady=5)
            
            ttk.Label(quest_frame, 
                     text=pergunta['pergunta'],
                     font=('Arial', 10, 'bold'),
                     wraplength=500,
                     justify='left').pack(anchor='w', pady=(0, 10))
            
            # Resposta correta
            resposta_correta = pergunta['opcoes'][pergunta['resposta']]
            ttk.Label(quest_frame, 
                     text=f"✅ Resposta correta: {resposta_correta}",
                     font=('Arial', 9),
                     foreground='green',
                     wraplength=500,
                     justify='left').pack(anchor='w', pady=2)
            
            # Resposta do usuário
            if resposta_usuario != -1:
                resposta_user = pergunta['opcoes'][resposta_usuario]
                correta = resposta_usuario == pergunta['resposta']
                ttk.Label(quest_frame, 
                         text=f"📝 Sua resposta: {resposta_user}",
                         font=('Arial', 9),
                         foreground='green' if correta else 'red',
                         wraplength=500,
                         justify='left').pack(anchor='w', pady=2)
                
                if not correta:
                    ttk.Label(quest_frame, 
                             text="❌ Resposta incorreta",
                             font=('Arial', 9, 'bold'),
                             foreground='red').pack(anchor='w', pady=2)
            else:
                ttk.Label(quest_frame, 
                         text="❌ Nenhuma resposta selecionada",
                         font=('Arial', 9, 'bold'),
                         foreground='red').pack(anchor='w', pady=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        ttk.Button(main_frame, 
                  text="Fechar", 
                  command=detalhes_window.destroy).pack(pady=10)

    def show_activities(self):
        """Exibe atividades - CORRIGIDO: Upload para professores"""
        self.clear_content()
        ttk.Label(self.content_area, text="🎯 ATIVIDADES", font=('Arial',14,'bold')).pack(pady=20)
        
        role_val = self.current_user.get('role','student') # type: ignore
        
        # CORREÇÃO: Botão para criar atividade para professores
        if role_val in ('teacher','professor','admin'):
            btn_frame = ttk.Frame(self.content_area)
            btn_frame.pack(pady=10)
            ttk.Button(btn_frame, text="➕ Nova Atividade", command=self.criar_atividade, width=20).pack()
        
        # Lista de atividades
        activities = self.load_json("activities")
        list_frame = ttk.LabelFrame(self.content_area, text='Atividades Disponíveis', padding=10)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        if not activities:
            ttk.Label(list_frame, text='Nenhuma atividade disponível').pack(pady=20)
        else:
            for activity in activities:
                frame = ttk.LabelFrame(list_frame, text=activity.get('titulo', ''), padding=10)
                frame.pack(fill='x', pady=5)
                
                ttk.Label(frame, text=f"Disciplina: {activity.get('disciplina', '')}").pack(anchor='w')
                ttk.Label(frame, text=f"Descricao: {activity.get('descricao', '')}").pack(anchor='w')
                ttk.Label(frame, text=f"Data de entrega: {activity.get('data_entrega', '')}").pack(anchor='w')
                ttk.Label(frame, text=f"Criado por: {activity.get('criado_por', '')}").pack(anchor='w')
                
                # Botão para baixar arquivo se existir
                if activity.get('arquivo'):
                    ttk.Button(frame, text="📥 Baixar Arquivo", 
                              command=lambda a=activity: self.download_file(a.get('arquivo'))).pack(anchor='e')

    def criar_atividade(self):
        """Cria nova atividade - CORRIGIDO"""
        activity_window = tk.Toplevel(self.root)
        activity_window.title("Nova Atividade")
        activity_window.geometry("500x400")
        
        main_frame = ttk.Frame(activity_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text="➕ NOVA ATIVIDADE", font=('Arial', 12, 'bold')).pack(pady=10)
        
        ttk.Label(main_frame, text="Título:").pack(anchor='w', pady=5)
        titulo_entry = ttk.Entry(main_frame, width=50)
        titulo_entry.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Disciplina:").pack(anchor='w', pady=5)
        disciplina_combo = ttk.Combobox(main_frame, values=["Engenharia de Software", "Programação em C", "Banco de Dados"])
        disciplina_combo.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Descrição:").pack(anchor='w', pady=5)
        descricao_text = scrolledtext.ScrolledText(main_frame, height=5, width=50)
        descricao_text.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Data de Entrega (DD/MM/AAAA):").pack(anchor='w', pady=5)
        data_entry = ttk.Entry(main_frame, width=20)
        data_entry.pack(anchor='w', pady=5)
        
        file_path = [None]
        
        def selecionar_arquivo():
            filename = filedialog.askopenfilename(
                title="Selecionar arquivo da atividade",
                filetypes=[("PDF","*.pdf"),("Documentos","*.docx *.txt"),("Imagens","*.jpg *.png"),("Todos","*.*")]
            )
            if filename:
                file_path[0] = filename # type: ignore
                ttk.Label(main_frame, text=f"Arquivo: {os.path.basename(filename)}").pack(anchor='w', pady=5)
        
        ttk.Button(main_frame, text="📎 Anexar Arquivo", command=selecionar_arquivo).pack(anchor='w', pady=10)
        
        def salvar_atividade():
            titulo = titulo_entry.get().strip()
            disciplina = disciplina_combo.get().strip()
            descricao = descricao_text.get("1.0", tk.END).strip()
            data_entrega = data_entry.get().strip()
            
            if not all([titulo, disciplina, descricao, data_entrega]):
                messagebox.showerror("Erro", "Preencha todos os campos obrigatórios!")
                return
            
            activities = self.load_json("activities")
            new_activity = {
                "id": max([a.get('id', 0) for a in activities] + [0]) + 1,
                "titulo": titulo,
                "disciplina": disciplina,
                "descricao": descricao,
                "data_entrega": data_entrega,
                "criado_por": self.current_user.get('name', ''),# type: ignore
                "arquivo": file_path[0],
                "data_criacao": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            }
            
            activities.append(new_activity)
            self.save_json("activities", activities)
            messagebox.showinfo("Sucesso", "Atividade criada com sucesso!")
            activity_window.destroy()
            self.show_activities()
        
        ttk.Button(main_frame, text="💾 Salvar Atividade", command=salvar_atividade).pack(pady=20)

    def download_file(self, filepath):
        """Faz download de arquivo"""
        if filepath and os.path.exists(filepath):
            try:
                if os.name == 'nt': 
                    os.startfile(filepath)
                else:
                    import subprocess
                    subprocess.Popen(['xdg-open', filepath])
            except Exception as e:
                messagebox.showerror('Erro', f'Não foi possível abrir o arquivo: {e}')
        else:
            messagebox.showwarning('Aviso', 'Arquivo não encontrado!')

    def show_turmas(self):
        """Exibe gerenciamento de turmas - CORRIGIDO: Criar turmas"""
        self.clear_content()
        ttk.Label(self.content_area, text="🏫 GERENCIAR TURMAS", font=('Arial',14,'bold')).pack(pady=20)
        
        role_val = self.current_user.get('role','student') # type: ignore
        
        # CORREÇÃO: Botão para criar turma para professores/admin
        if role_val in ('teacher','professor','admin'):
            btn_frame = ttk.Frame(self.content_area)
            btn_frame.pack(pady=10)
            ttk.Button(btn_frame, text="➕ Nova Turma", command=self.criar_turma, width=20).pack()
        
        turmas = self.load_json("turmas")
        
        if not turmas:
            ttk.Label(self.content_area, text="Nenhuma turma cadastrada.").pack(pady=20)
            return
        
        for turma in turmas:
            frame = ttk.LabelFrame(self.content_area, text=f"Turma {turma.get('codigo', '')}", padding=10)
            frame.pack(fill='x', pady=5, padx=20)
            
            ttk.Label(frame, text=f"Disciplina: {turma.get('disciplina', '')}").pack(anchor='w')
            ttk.Label(frame, text=f"Professor: {turma.get('professor', '')}").pack(anchor='w')
            
            # Mostrar alunos da turma
            users = self.load_json("users")
            alunos_info = []
            for email in turma.get('alunos', []):
                aluno = next((u for u in users if u.get('email') == email), None)
                if aluno:
                    alunos_info.append(aluno.get('name', ''))
            
            ttk.Label(frame, text=f"Alunos: {', '.join(alunos_info) if alunos_info else 'Nenhum aluno'}").pack(anchor='w')
            
            # Botões de ação para professores/admin
            if role_val in ('teacher','professor','admin'):
                btn_frame = ttk.Frame(frame)
                btn_frame.pack(anchor='e', pady=5)
                ttk.Button(btn_frame, text="👥 Gerenciar Alunos", 
                          command=lambda t=turma: self.gerenciar_alunos_turma(t)).pack(side='left', padx=2)

    def criar_turma(self):
        """Cria nova turma - CORRIGIDO"""
        turma_window = tk.Toplevel(self.root)
        turma_window.title("Nova Turma")
        turma_window.geometry("400x300")
        
        main_frame = ttk.Frame(turma_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text="➕ NOVA TURMA", font=('Arial', 12, 'bold')).pack(pady=10)
        
        ttk.Label(main_frame, text="Código da Turma:").pack(anchor='w', pady=5)
        codigo_entry = ttk.Entry(main_frame, width=20)
        codigo_entry.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Disciplina:").pack(anchor='w', pady=5)
        disciplina_combo = ttk.Combobox(main_frame, values=["Engenharia de Software", "Programação em C", "Banco de Dados"])
        disciplina_combo.pack(fill='x', pady=5)
        
        ttk.Label(main_frame, text="Professor:").pack(anchor='w', pady=5)
        professor_entry = ttk.Entry(main_frame, width=30)
        professor_entry.insert(0, self.current_user.get('name', '')) # type: ignore
        professor_entry.pack(fill='x', pady=5)
        
        def salvar_turma():
            codigo = codigo_entry.get().strip()
            disciplina = disciplina_combo.get().strip()
            professor = professor_entry.get().strip()
            
            if not all([codigo, disciplina, professor]):
                messagebox.showerror("Erro", "Preencha todos os campos!")
                return
            
            turmas = self.load_json("turmas")
            
            # Verificar se código já existe
            if any(t.get('codigo') == codigo for t in turmas):
                messagebox.showerror("Erro", "Código de turma já existe!")
                return
            
            new_turma = {
                "id": max([t.get('id', 0) for t in turmas] + [0]) + 1,
                "codigo": codigo,
                "disciplina": disciplina,
                "professor": professor,
                "alunos": [],
                "data_criacao": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            }
            
            turmas.append(new_turma)
            self.save_json("turmas", turmas)
            messagebox.showinfo("Sucesso", "Turma criada com sucesso!")
            turma_window.destroy()
            self.show_turmas()
        
        ttk.Button(main_frame, text="💾 Salvar Turma", command=salvar_turma).pack(pady=20)

    def gerenciar_alunos_turma(self, turma):
        """Gerencia alunos da turma"""
        manage_window = tk.Toplevel(self.root)
        manage_window.title(f"Gerenciar Alunos - {turma.get('codigo', '')}")
        manage_window.geometry("500x400")
        
        main_frame = ttk.Frame(manage_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text=f"Alunos da Turma {turma.get('codigo', '')}", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Lista de alunos disponíveis
        users = self.load_json("users")
        students = [u for u in users if u.get('role') in ['student', 'aluno']]
        alunos_turma = turma.get('alunos', [])
        
        # Frame para adicionar aluno
        add_frame = ttk.LabelFrame(main_frame, text="Adicionar Aluno", padding=10)
        add_frame.pack(fill='x', pady=10)
        
        aluno_var = tk.StringVar()
        aluno_combo = ttk.Combobox(add_frame, textvariable=aluno_var, state="readonly")
        alunos_disponiveis = [s for s in students if s.get('email') not in alunos_turma]
        aluno_combo['values'] = [s.get('name', '') for s in alunos_disponiveis]
        if alunos_disponiveis:
            aluno_combo.set("Selecione um aluno")
        aluno_combo.pack(fill='x', pady=5)
        
        def adicionar_aluno():
            aluno_nome = aluno_var.get()
            if not aluno_nome or aluno_nome == "Selecione um aluno":
                return
            
            aluno_data = next((s for s in alunos_disponiveis if s.get('name') == aluno_nome), None)
            if aluno_data:
                alunos_turma.append(aluno_data.get('email'))
                turma['alunos'] = alunos_turma
                
                # Atualizar no arquivo
                turmas = self.load_json("turmas")
                for t in turmas:
                    if t.get('id') == turma.get('id'):
                        t['alunos'] = alunos_turma
                        break
                self.save_json("turmas", turmas)
                messagebox.showinfo("Sucesso", f"Aluno {aluno_nome} adicionado à turma!")
                manage_window.destroy()
                self.show_turmas()
        
        ttk.Button(add_frame, text="➕ Adicionar", command=adicionar_aluno).pack(pady=5)
        
        # Lista de alunos atuais
        if alunos_turma:
            list_frame = ttk.LabelFrame(main_frame, text="Alunos na Turma", padding=10)
            list_frame.pack(fill='both', expand=True, pady=10)
            
            for email in alunos_turma:
                aluno_data = next((u for u in users if u.get('email') == email), None)
                if aluno_data:
                    aluno_frame = ttk.Frame(list_frame)
                    aluno_frame.pack(fill='x', pady=2)
                    ttk.Label(aluno_frame, text=aluno_data.get('name', '')).pack(side='left')
                    
                    def remover(aluno_email=email):
                        turma['alunos'].remove(aluno_email)
                        turmas = self.load_json("turmas")
                        for t in turmas:
                            if t.get('id') == turma.get('id'):
                                t['alunos'] = turma['alunos']
                                break
                        self.save_json("turmas", turmas)
                        messagebox.showinfo("Sucesso", "Aluno removido da turma!")
                        manage_window.destroy()
                        self.show_turmas()
                    
                    ttk.Button(aluno_frame, text="❌ Remover", command=remover).pack(side='right')
        else:
            ttk.Label(main_frame, text="Nenhum aluno nesta turma.").pack(pady=20)

    def show_profile(self):
        """Exibe e permite edição do perfil - CORRIGIDO"""
        self.clear_content()
        ttk.Label(self.content_area, text="👤 MEU PERFIL", font=('Arial',14,'bold')).pack(pady=20)
        
        users = self.load_json("users")
        current_user_data = next((u for u in users if u.get('id') == self.current_user.get('id')), None) # type: ignore
        
        if not current_user_data:
            messagebox.showerror("Erro", "Perfil não encontrado!")
            return
        
        form_frame = ttk.LabelFrame(self.content_area, text="Editar Perfil", padding=20)
        form_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, sticky='w', pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.insert(0, current_user_data.get('name', ''))
        name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Email:").grid(row=1, column=0, sticky='w', pady=5)
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.insert(0, current_user_data.get('email', ''))
        email_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Campus:").grid(row=2, column=0, sticky='w', pady=5)
        campus_combo = ttk.Combobox(form_frame, values=["Tatuape", "Marques", "Norte"], state="readonly")
        campus_combo.set(current_user_data.get('campus', 'Tatuape'))
        campus_combo.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Nova Senha:").grid(row=3, column=0, sticky='w', pady=5)
        password_entry = ttk.Entry(form_frame, width=30, show="*")
        password_entry.grid(row=3, column=1, pady=5, padx=5)
        
        def salvar_perfil():
            novo_nome = name_entry.get().strip()
            novo_email = email_entry.get().strip().lower()
            novo_campus = campus_combo.get()
            nova_senha = password_entry.get().strip()
            
            if not novo_nome or not novo_email:
                messagebox.showerror("Erro", "Nome e email são obrigatórios!")
                return
            
            # Verificar se email já existe (exceto para o próprio usuário)
            for user in users:
                if user.get('id') != self.current_user.get('id') and user.get('email') == novo_email:# type: ignore
                    messagebox.showerror("Erro", "Email já está em uso!")
                    return
            
            # Atualizar dados
            current_user_data['name'] = novo_nome
            current_user_data['email'] = novo_email
            current_user_data['campus'] = novo_campus
            
            if nova_senha:
                current_user_data['password'] = self.hash_password(nova_senha)
            
            self.save_json("users", users)
            
            # Atualizar usuário atual
            self.current_user['name'] = novo_nome # type: ignore
            self.current_user['email'] = novo_email # type: ignore
            self.current_user['campus'] = novo_campus # type: ignore
            
            messagebox.showinfo("Sucesso", "Perfil atualizado com sucesso!")
            self.show_dashboard()
        
        ttk.Button(form_frame, text="💾 Salvar Alterações", command=salvar_perfil).grid(row=4, column=1, pady=10, sticky='e')

    def show_students(self):
        """Exibe lista de alunos"""
        self.clear_content()
        ttk.Label(self.content_area, text="👥 ALUNOS", font=('Arial',14,'bold')).pack(pady=20)
        
        users = self.load_json("users")
        students = [u for u in users if u.get('role') in ['student', 'aluno']]
        
        if not students:
            ttk.Label(self.content_area, text="Nenhum aluno cadastrado.").pack(pady=20)
            return
        
        for student in students:
            frame = ttk.Frame(self.content_area)
            frame.pack(fill='x', pady=2, padx=20)
            ttk.Label(frame, text=f"{student.get('name', '')} - {student.get('email', '')} - {student.get('campus', '')}").pack(anchor='w')

    def clear_content(self):
        """Limpa apenas a área de conteúdo"""
        if self.content_area:
            for widget in self.content_area.winfo_children():
                widget.destroy()

    def run(self):
        """Inicia a aplicação"""
        print('[PIM] Interface Tk criada')
        self.root.mainloop()

if __name__ == "__main__":
    try:
        print('[PIM] Iniciando aplicação...')
        app = PIMSystem()
        app.run()
    except Exception as e:
        import traceback
        print('Erro na aplicação:')
        traceback.print_exc()