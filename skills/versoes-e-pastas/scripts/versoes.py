# -*- coding: utf-8 -*-
"""Versões de arquivo no padrão vX.Y: inventário de pasta e cálculo da próxima versão.

Só lê. Nunca move, renomeia nem apaga: quem move é o Claude, depois da regra ou da aprovação.

    python versoes.py proxima <arquivo> pequena|grande
    python versoes.py inventario <pasta> [--recursivo] [--sem-hash] [--json]
"""
import argparse, hashlib, json, re, sys, time
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

NOVO = re.compile(r'^(?P<base>.+?)_[vV](?P<x>\d+)\.(?P<y>\d+)(?P<resto>.*)$')
LEGADO = re.compile(r'^(?P<base>.+?)_[vV](?P<n>\d{1,3})(?![.\d])(?P<resto>.*)$')
COPIA = re.compile(r'(\s\(\d+\)|\s-\s(Copia|Cópia|Copy))$', re.I)
STATUS = re.compile(r'[\s_\-]+(final|revisad[oa]|ok|definitiv[oa]|aprovad[oa])$', re.I)
ANO = re.compile(r'[\s_\-]+(19|20)\d{2}$')
PASTAS_OLD = {'old', 'antigos', 'antigo', 'versoes antigas', 'versões antigas'}
IGNORAR = {'readme.md', 'desktop.ini', 'thumbs.db', '.ds_store'}
LIMITE_ARQUIVOS, LIMITE_MATERIAIS, DIAS_RECENTE = 6, 3, 7


def ler_nome(nome):
    """Devolve (base, versao, tipo, resto). tipo: 'novo', 'legado' ou 'sem'."""
    stem = Path(nome).stem
    m = NOVO.match(stem)
    if m:
        return m['base'], (int(m['x']), int(m['y'])), 'novo', m['resto']
    m = LEGADO.match(stem)
    if m:
        return m['base'], (int(m['n']),), 'legado', m['resto']
    return stem, None, 'sem', ''


def sem_status(base):
    """Separa palavra de status do fim do nome-base: ('Notas call', 'final')."""
    m = STATUS.search(base)
    return (base[:m.start()], m.group(1)) if m else (base, '')


def chave_ordem(tipo, versao):
    # qualquer vX.Y é mais nova que qualquer vNN, que é mais nova que arquivo sem versão
    return ({'sem': 0, 'legado': 1, 'novo': 2}[tipo], versao or ())


def proxima(arquivo, tipo_mudanca):
    p = Path(arquivo)
    base, versao, tipo, resto = ler_nome(p.name)
    avisos = []
    base, status = sem_status(base)
    if status:
        avisos.append('a palavra %r saiu do nome, porque a regra não usa sufixo de status' % status)
    if resto:
        avisos.append('o nome atual tem sufixo depois da versão (%r); a próxima sai sem ele' % resto)
    if tipo != 'novo':
        x, y = 1, 1
        avisos.append('arquivo %s: a próxima reinicia em v1.1'
                      % ('no padrão antigo' if tipo == 'legado' else 'sem versão'))
    elif tipo_mudanca == 'pequena':
        x, y = versao[0], versao[1] + 1
    else:
        x, y = versao[0] + 1, 1
    return '%s_v%d.%d%s' % (base, x, y, p.suffix), avisos


def md5(caminho):
    h = hashlib.md5()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def eh_old(pasta):
    return pasta.name.strip().lower() in PASTAS_OLD


def analisar_pasta(pasta):
    vivos, travas, old_dirs, subpastas = [], [], [], []
    for item in sorted(pasta.iterdir(), key=lambda x: x.name.lower()):
        if item.is_dir():
            (old_dirs if eh_old(item) else subpastas).append(item)
        elif item.name.startswith('~$'):
            travas.append(item.name[2:])
        elif item.name.lower() not in IGNORAR:
            vivos.append(item)
    materiais = defaultdict(list)
    agora = time.time()
    for f in vivos:
        base, versao, tipo, resto = ler_nome(f.name)
        base, status = sem_status(COPIA.sub('', base))
        materiais[base].append({
            'arquivo': f.name, 'tipo': tipo, 'versao': versao, 'sufixo': resto, 'status': status,
            'copia': bool(COPIA.search(Path(f.name).stem)),
            'recente': (agora - f.stat().st_mtime) < DIAS_RECENTE * 86400,
            # o Word grava a trava como ~$ mais o nome sem os dois primeiros caracteres
            'aberto': any(t and f.name.endswith(t) for t in travas),
        })
    saida = []
    for base, arqs in sorted(materiais.items(), key=lambda kv: kv[0].lower()):
        arqs.sort(key=lambda a: chave_ordem(a['tipo'], a['versao']))
        topo = chave_ordem(arqs[-1]['tipo'], arqs[-1]['versao'])
        vigentes = [a for a in arqs if chave_ordem(a['tipo'], a['versao']) == topo]
        duvidas = []
        if any(a['tipo'] == 'sem' for a in arqs) and any(a['tipo'] != 'sem' for a in arqs):
            duvidas.append('há arquivo sem versão ao lado de versões numeradas: qual é o vigente?')
        exts = {Path(a['arquivo']).suffix.lower() for a in vigentes}
        if len(vigentes) > 1 and len(exts) < len(vigentes):
            duvidas.append('mais de um arquivo disputa o lugar de vigente: %s' % ' | '.join(a['arquivo'] for a in vigentes))
        for a in arqs:
            if a['sufixo']:
                duvidas.append('%s: sufixo depois da versão' % a['arquivo'])
            if a['status']:
                duvidas.append('%s: "%s" no nome, pode ser a cópia entregue' % (a['arquivo'], a['status']))
            if a['copia']:
                duvidas.append('%s: parece cópia de download ou duplicata' % a['arquivo'])
            # recente só importa em quem sairia do lugar: o vigente fica de qualquer jeito
            if a['recente'] and a not in vigentes:
                duvidas.append('%s: candidato a old, mas modificado nos últimos %d dias' % (a['arquivo'], DIAS_RECENTE))
            if a['aberto']:
                duvidas.append('%s: está aberto (arquivo ~$ presente)' % a['arquivo'])
        saida.append({
            'material': base,
            'vigente': [a['arquivo'] for a in vigentes],
            'candidatos_old': [a['arquivo'] for a in arqs if a not in vigentes],
            'legados': [a['arquivo'] for a in arqs if a['tipo'] == 'legado'],
            'duvidas': duvidas,
        })
    # mesmo material com ano no nome ("Deck 2025" e "Deck 2026") não é agrupado, só sinalizado
    por_raiz = defaultdict(list)
    for m in saida:
        por_raiz[ANO.sub('', m['material'])].append(m)
    for grupo in por_raiz.values():
        if len(grupo) > 1:
            nomes = [m['material'] for m in grupo]
            for m in grupo:
                outros = ', '.join(n for n in nomes if n != m['material'])
                m['duvidas'].append('pode ser o mesmo material que "%s", com ano diferente no nome' % outros)
    return {
        'pasta': str(pasta),
        'arquivos_fora_de_old': len(vivos),
        'materiais': saida,
        'pastas_old': [d.name for d in old_dirs],
        'subpastas': [d.name for d in subpastas],
        'travas': travas,
        'baguncada': len(vivos) > LIMITE_ARQUIVOS or len(saida) >= LIMITE_MATERIAIS,
    }, subpastas


def duplicados(raiz, recursivo):
    por_tamanho = defaultdict(list)
    it = raiz.rglob('*') if recursivo else raiz.iterdir()
    for f in it:
        if f.is_file() and not f.name.startswith('~$') and f.name.lower() not in IGNORAR:
            por_tamanho[f.stat().st_size].append(f)
    grupos = defaultdict(list)
    for tam, fs in por_tamanho.items():
        if len(fs) > 1 and tam > 0:          # só lê conteúdo quando o tamanho coincide
            for f in fs:
                grupos[md5(f)].append(str(f.relative_to(raiz)))
    return [sorted(v) for v in grupos.values() if len(v) > 1]


def inventario(raiz, recursivo, com_hash):
    relatorio, fila = [], [raiz]
    while fila:
        pasta = fila.pop(0)
        r, subs = analisar_pasta(pasta)
        relatorio.append(r)
        if recursivo:
            fila.extend(subs)
    dups = duplicados(raiz, recursivo) if com_hash else None
    return relatorio, dups


def imprimir(relatorio, dups, raiz):
    for r in relatorio:
        p = Path(r['pasta'])
        print('=== %s ===' % (p.relative_to(raiz) if p != raiz else '.'))
        print('arquivos fora de old: %d | materiais: %d | pasta bagunçada: %s' % (
            r['arquivos_fora_de_old'], len(r['materiais']), 'sim' if r['baguncada'] else 'não'))
        if r['pastas_old']:
            print('pasta de antigos já existente: %s' % ', '.join(r['pastas_old']))
        if r['subpastas']:
            print('subpastas: %s' % ', '.join(r['subpastas']))
        for m in r['materiais']:
            print('\n  material: %s' % m['material'])
            print('    vigente: %s' % ' | '.join(m['vigente']))
            if m['candidatos_old']:
                print('    candidatos a old (%d): %s' % (len(m['candidatos_old']), ' | '.join(m['candidatos_old'])))
            if m['legados']:
                print('    no padrão antigo vNN: %d' % len(m['legados']))
            for d in m['duvidas']:
                print('    dúvida: %s' % d)
        print()
    if dups is None:
        print('duplicados: não conferido (--sem-hash)')
    elif dups:
        print('arquivos idênticos por conteúdo:')
        for g in dups:
            print('  - ' + ' = '.join(g))
    else:
        print('arquivos idênticos por conteúdo: nenhum')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p1 = sub.add_parser('proxima')
    p1.add_argument('arquivo')
    p1.add_argument('mudanca', choices=['pequena', 'grande'])
    p2 = sub.add_parser('inventario')
    p2.add_argument('pasta')
    p2.add_argument('--recursivo', action='store_true')
    p2.add_argument('--sem-hash', action='store_true',
                    help='não lê conteúdo; use no drive, onde ler força o download do arquivo')
    p2.add_argument('--json', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'proxima':
        nome, avisos = proxima(a.arquivo, a.mudanca)
        print(nome)
        for av in avisos:
            print('aviso: ' + av, file=sys.stderr)
    else:
        raiz = Path(a.pasta)
        if not raiz.is_dir():
            raise SystemExit('pasta não encontrada: %s' % raiz)
        rel, dups = inventario(raiz, a.recursivo, not a.sem_hash)
        if a.json:
            print(json.dumps({'pastas': rel, 'duplicados': dups}, ensure_ascii=False, indent=1))
        else:
            imprimir(rel, dups, raiz)


if __name__ == '__main__':
    main()
