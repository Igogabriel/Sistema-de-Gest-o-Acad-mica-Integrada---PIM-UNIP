
PIM Platform - Versão Completa Corrigida

Arquivos incluídos:
- platform.py        -> Aplicação principal (Flask + Tkinter + IA + C optional)
- c_module.c         -> Código em C para ordenar idades (opcional)
- students.json      -> Dados dos alunos (inicialmente vazio [])
- turmas.json        -> Dados das turmas
- aulas.json         -> Dados do diário de aulas
- activities.json    -> Metadados das atividades (uploads)
- uploads/           -> Pasta para arquivos enviados

Instruções rápidas:
1) Instale dependências:
   pip install Flask requests
2) (Opcional) Compile o módulo C:
   - Linux: gcc -shared -fPIC c_module.c -o libc_module.so
   - Windows (MinGW): gcc -shared -o c_module.dll c_module.c
   Coloque o .so ou .dll na mesma pasta de platform.py
3) Execute:
   python platform.py
   - A aplicação abrirá a interface e iniciará um servidor Flask local (porta 5000)
4) Use as abas para cadastrar alunos, turmas, registrar aulas, enviar atividades, calcular médias e usar o assistente IA.

Observações:
- O script verifica se existe um arquivo/pasta 'flask' local e aborta com instrução para renomear, evitando o erro de import circular.
- Para usar em rede local com múltiplas máquinas, execute platform.py na máquina servidor e nas máquinas clientes ajuste a variável API_BASE no topo do arquivo para apontar ao IP do servidor (ex: http://192.168.0.10:5000).

Média final (requisito PIM):
média = ((NP1*40) + (NP2*40) + (PIM*20)) / 10
se média >= 7.0 -> Aprovado, caso contrário Reprovado.
