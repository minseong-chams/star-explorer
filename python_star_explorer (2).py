# -*- coding: utf-8 -*-
"""STAR CODE 2.0: 별빛 탐사대 — adaptive offline Python learning game (Python 3.10+)."""
import ast
import contextlib
import io
import json
import random
import subprocess
import sys
import threading
import time
import queue
from pathlib import Path


def mission(title, planet, topic, task, concept, hint, starter, tests, solution):
    return dict(title=title, planet=planet, topic=topic, task=task, concept=concept,
                hint=hint, starter=starter, tests=tests, solution=solution)


MISSIONS = [
    mission('첫 교신', '지구 관제소', 'print() · 문자열',
            '탐사선의 무전기를 켜고 READY를 화면에 출력해 봐.',
            'print()는 괄호 안의 값을 화면에 보여 줘. 글자는 따옴표로 감싸야 해.\n예: print("Hello")',
            'READY는 숫자가 아닌 문자열이야. print()와 따옴표가 필요해.',
            '# 무전 메시지를 출력해 봐\n', [({}, 'READY')], 'print("READY")'),
    mission('연료 충전', '지구 관제소', '변수 · 덧셈',
            '현재 연료 fuel에 새로 받은 refill을 더한 최종 연료량을 출력해 봐.',
            '변수는 값을 저장하는 이름이야. +로 두 값을 더하고, =로 결과를 저장할 수 있어.\n예: total = a + b',
            'fuel과 refill을 더해서 출력하면 돼. 숫자를 직접 넣으면 다른 연료량에는 실패해.',
            '# fuel, refill은 자동으로 주어져\n', [({'fuel': 12, 'refill': 8}, '20'), ({'fuel': 4, 'refill': 19}, '23'), ({'fuel': 0, 'refill': 5}, '5')],
            'total = fuel + refill\nprint(total)'),
    mission('발사대 계산', '달 기지', '곱셈 · 뺄셈',
            '장치 한 개당 energy만큼 에너지가 필요해. count개를 작동한 후 남는 배터리 battery를 출력해.',
            '*는 곱셈, -는 뺄셈이야. 곱셈을 먼저 계산해.\n예: 50 - 4 * 3은 38이야.',
            '전체 사용량은 energy * count야. 배터리에서 빼 줘.',
            '# battery, energy, count가 주어져\n', [({'battery': 100, 'energy': 8, 'count': 3}, '76'), ({'battery': 50, 'energy': 4, 'count': 7}, '22'), ({'battery': 40, 'energy': 10, 'count': 4}, '0')],
            'print(battery - energy * count)'),
    mission('암석 나누기', '달 기지', '// · %',
            '암석 rocks개를 상자 하나에 capacity개씩 넣어. 꽉 찬 상자 수와 남은 암석 수를 각각 한 줄씩 출력해.',
            '//는 몫, %는 나머지를 구해.\n예: 17 // 5는 3, 17 % 5는 2야.',
            '첫 번째 print에서는 //, 두 번째 print에서는 %를 써 봐.',
            '# rocks, capacity가 주어져\n', [({'rocks': 23, 'capacity': 5}, '4\n3'), ({'rocks': 12, 'capacity': 4}, '3\n0'), ({'rocks': 3, 'capacity': 8}, '0\n3')],
            'print(rocks // capacity)\nprint(rocks % capacity)'),
    mission('기지 문 열기', '화성', 'if · else',
            '배터리 power가 30 이상이면 OPEN, 그렇지 않으면 WAIT를 출력해.',
            'if 뒤에는 조건을 쓰고 콜론(:)을 붙여. 조건이 맞을 때 실행할 줄은 공백 4칸 들여쓰기 해. else는 나머지 경우야.\n예: if x >= 5:\n    print("OK")',
            '30도 OPEN이므로 >가 아니라 >=를 사용해야 해.',
            '# power가 주어져\n', [({'power': 42}, 'OPEN'), ({'power': 30}, 'OPEN'), ({'power': 29}, 'WAIT')],
            'if power >= 30:\n    print("OPEN")\nelse:\n    print("WAIT")'),
    mission('기상 관측소', '화성', 'if · elif · else',
            '온도 temp가 0 미만이면 COLD, 30 이상이면 HOT, 그 사이면 NORMAL을 출력해.',
            'elif는 앞 조건이 거짓일 때 또 다른 조건을 검사해. 마지막 else는 나머지 경우를 뜻해.',
            'if로 0 미만인지, elif로 30 이상인지 확인하고 else로 나머지를 처리해.',
            '# temp가 주어져\n', [({'temp': -4}, 'COLD'), ({'temp': 0}, 'NORMAL'), ({'temp': 30}, 'HOT'), ({'temp': 29}, 'NORMAL')],
            'if temp < 0:\n    print("COLD")\nelif temp >= 30:\n    print("HOT")\nelse:\n    print("NORMAL")'),
    mission('탐사 드론 연속 발사', '소행성 띠', 'for · range()',
            '드론 n대를 발사해. 1부터 n까지 번호를 차례로 한 줄에 하나씩 출력해.',
            'for와 range()를 사용하면 반복할 수 있어. range(1, 4)는 1, 2, 3이야. 끝 숫자는 포함되지 않아.',
            'range(1, n + 1)을 이용해. 반복할 때마다 번호를 출력해 봐.',
            '# n이 주어져\n', [({'n': 4}, '1\n2\n3\n4'), ({'n': 1}, '1'), ({'n': 6}, '1\n2\n3\n4\n5\n6')],
            'for i in range(1, n + 1):\n    print(i)'),
    mission('추진력 합산', '소행성 띠', 'for · 누적합',
            '1부터 n까지의 모든 정수를 더한 결과를 출력해. 반복문을 사용해 봐.',
            '누적합은 처음에 total = 0으로 시작한 뒤, 반복할 때마다 total에 값을 더하는 방법이야.\n예: total += i',
            'for 반복문 안에서 total += i를 실행하고, 반복문이 끝난 다음 total을 출력해.',
            '# n이 주어져\n', [({'n': 5}, '15'), ({'n': 10}, '55'), ({'n': 1}, '1')],
            'total = 0\nfor i in range(1, n + 1):\n    total += i\nprint(total)'),
    mission('카운트다운', '목성 궤도', 'while 반복문',
            '남은 시간 seconds부터 1까지 거꾸로 한 줄씩 출력한 후 GO를 출력해. while을 써 봐.',
            'while은 조건이 참인 동안 계속 반복해. 반복이 끝나려면 조건을 바꾸는 코드가 있어야 해.\n예: x -= 1',
            'while seconds > 0: 안에서 seconds를 출력하고 1씩 줄여. GO는 반복문 밖에서 출력해.',
            '# seconds가 주어져\n', [({'seconds': 3}, '3\n2\n1\nGO'), ({'seconds': 1}, '1\nGO'), ({'seconds': 5}, '5\n4\n3\n2\n1\nGO')],
            'while seconds > 0:\n    print(seconds)\n    seconds -= 1\nprint("GO")'),
    mission('광물 스캐너', '목성 궤도', '리스트 · len()',
            '수집한 광물의 번호가 들어 있는 리스트 minerals의 개수와 첫 번째 번호를 각각 한 줄씩 출력해.',
            '리스트는 여러 값을 순서대로 보관해. len(리스트)는 개수, 리스트[0]은 첫 번째 값이야. 인덱스는 0부터 시작해.',
            'len(minerals)와 minerals[0]을 각각 출력해 봐.',
            '# minerals가 주어져\n', [({'minerals': [7, 3, 9]}, '3\n7'), ({'minerals': [12]}, '1\n12'), ({'minerals': [4, 6, 8, 2]}, '4\n4')],
            'print(len(minerals))\nprint(minerals[0])'),
    mission('희귀 광물 찾기', '토성 고리', '리스트 · for · if',
            'minerals 리스트에서 10 이상인 광물 번호의 개수를 출력해.',
            'for value in 리스트:를 쓰면 리스트의 값을 하나씩 꺼낼 수 있어. 반복문 안에 if를 넣으면 조건에 맞는 값만 셀 수 있어.',
            'count = 0으로 시작해. 각 값을 검사하고 10 이상이라면 count를 1 늘려.',
            '# minerals가 주어져\n', [({'minerals': [3, 10, 12, 7]}, '2'), ({'minerals': [8, 9]}, '0'), ({'minerals': [10, 20, 30]}, '3')],
            'count = 0\nfor value in minerals:\n    if value >= 10:\n        count += 1\nprint(count)'),
    mission('통신 암호 변환', '토성 고리', '문자열 · upper()',
            '관제소가 보낸 message를 모두 대문자로 바꾸어 출력해.',
            '문자열에는 여러 가지 기능이 있어. message.upper()는 모든 영어 소문자를 대문자로 바꾼 새 문자열을 만들어.',
            'message.upper()를 print() 안에 넣어 봐.',
            '# message가 주어져\n', [({'message': 'star'}, 'STAR'), ({'message': 'Hello 42'}, 'HELLO 42'), ({'message': 'mArS'}, 'MARS')],
            'print(message.upper())'),
    mission('조종사 인증', '천왕성', 'input() · int()',
            '키보드로 입력받은 숫자에 7을 더한 값을 출력해. input()으로 값을 받아야 해.',
            'input()은 입력을 문자열로 받아. 숫자 계산을 하려면 int(input())으로 정수로 바꿔야 해.',
            'code = int(input())으로 입력을 받고 code + 7을 출력해.',
            '# input()을 사용해 봐\n', [({'_stdin': ['10']}, '17'), ({'_stdin': ['3']}, '10'), ({'_stdin': ['-2']}, '5')],
            'code = int(input())\nprint(code + 7)'),
    mission('탐사선 수리', '해왕성', 'def · return',
            '함수 repair(x)를 정의해. x가 100보다 작으면 10을 더하고, 결과가 100을 넘지 않도록 해. repair(power)의 결과를 출력해.',
            'def로 함수를 만들고 return으로 계산 결과를 돌려줘. min(a, b)는 작은 값을 골라 줘.\n예: def double(x):\n    return x * 2',
            'return min(x + 10, 100)을 활용하거나 if로 100을 넘는지 검사할 수 있어. 마지막 줄에 함수를 호출해 출력해.',
            '# power가 주어져\n', [({'power': 67}, '77'), ({'power': 95}, '100'), ({'power': 100}, '100')],
            'def repair(x):\n    return min(x + 10, 100)\n\nprint(repair(power))'),
    mission('최종 미션: 별빛 결정', '별빛 성운', '종합 · 리스트 · 조건',
            'samples 리스트에서 짝수인 값만 골라 모두 더해. 합계를 출력하면 탐사선의 최종 엔진이 작동해!',
            '어떤 수를 2로 나눈 나머지가 0이면 짝수야. for로 값을 꺼내고 if로 조건을 검사하고 +=로 합계를 구해 보자.',
            'if value % 2 == 0:을 사용해서 짝수인지 판단해. total에 값 자체를 더해야 해.',
            '# samples가 주어져\n', [({'samples': [3, 8, 2, 9]}, '10'), ({'samples': [1, 3, 5]}, '0'), ({'samples': [2, 4, 6, 1]}, '12'), ({'samples': []}, '0')],
            'total = 0\nfor value in samples:\n    if value % 2 == 0:\n        total += value\nprint(total)'),
]


# Each animated lesson uses a worked example different from the mission tests.
# A frame contains the spoken-in-text explanation, a real Python fragment, and
# illustrated data cards (kind, label, value).
def step(description, code, *cards):
    return dict(description=description, code=code, cards=cards)


def lesson(frames, question, choices, answer, explanation, cards):
    return dict(frames=frames, question=question, choices=choices, answer=answer,
                explanation=explanation, cards=cards)


LESSONS = [
    lesson([
        step('로봇이 관제소에 글자 GO를 보내려고 해. 글자 데이터는 문자열이야.', '# 보낼 메시지: GO', ('radio','메시지','GO')),
        step('파이썬에서 글자를 그대로 쓰려면 따옴표로 감싸. print()의 괄호 안에 넣어 줘.', 'print("GO")', ('text','문자열','"GO"'), ('function','출력 명령','print()')),
        step('print()가 실행되면 따옴표는 보이지 않고 안쪽 글자만 화면에 나타나.', 'print("GO")  # GO 출력', ('function','print()','"GO"'), ('result','화면 출력','GO')),
    ], 'print("STAR")를 실행하면 무엇이 출력될까?', ['"STAR"', 'STAR', 'print(STAR)'], 1, '따옴표는 문자열의 시작과 끝을 표시해. 출력에는 따옴표가 나타나지 않아.', [('function','실행할 코드','print("STAR")'), ('result','예상 출력','?')]),
    lesson([
        step('연료통 두 개에 서로 다른 양의 연료가 있어. 변수는 이렇게 값을 담는 이름이야.', 'a = 9\nb = 6', ('battery','a','9'), ('battery','b','6')),
        step('두 연료의 값을 +로 더하면 15가 돼. 계산 결과를 total에 저장할 수 있어.', 'total = a + b', ('battery','a','9'), ('op','','+'), ('battery','b','6'), ('result','total','15')),
        step('저장한 total을 print()로 출력해. a와 b의 값이 바뀌어도 다시 계산할 수 있어.', 'print(total)', ('battery','total','15'), ('result','화면 출력','15')),
    ], 'a = 7, b = 12일 때 print(a + b)의 결과는?', ['19', '712', '5'], 0, '정수 두 개를 더하면 이어 붙이지 않고 합계 19를 계산해.', [('battery','a','7'), ('op','','+'), ('battery','b','12'), ('result','출력','?')]),
    lesson([
        step('탐사 장치마다 연료 3이 필요하고, 장치는 5개야.', 'e = 3\nn = 5', ('battery','한 장치당','3'), ('drone','장치 수','5')),
        step('3을 5번 사용하는 것은 곱셈으로 계산할 수 있어.', 'used = e * n', ('battery','e','3'), ('op','','×'), ('drone','n','5'), ('result','사용한 양','15')),
        step('처음 연료가 40이라면 사용량 15를 빼서 남은 연료를 구해.', 'print(40 - used)', ('battery','처음','40'), ('op','','−'), ('battery','사용','15'), ('result','남은 양','25')),
    ], '60 - 7 * 4의 결과는?', ['212', '53', '32'], 2, '곱셈을 먼저 해 7 × 4 = 28, 그다음 60 - 28 = 32야.', [('battery','처음 연료','60'), ('drone','7 × 4','28'), ('result','남은 연료','?')]),
    lesson([
        step('암석 14개를 상자당 4개씩 담는다고 생각해 봐.', 'rocks = 14\nsize = 4', ('rocks','암석','14'), ('crate','한 상자','4')),
        step('꽉 찬 상자 3개를 만들면 12개를 썼어. //로 몫을 구해.', 'boxes = rocks // size', ('rocks','암석','14'), ('op','','//'), ('crate','한 상자','4'), ('result','상자 수','3')),
        step('상자에 넣지 못한 암석은 2개야. %로 나머지를 구해.', 'left = rocks % size', ('crate','꽉 찬 상자','3 × 4'), ('rocks','남은 암석','2'), ('result','나머지','2')),
    ], '19개를 6개씩 담으면 꽉 찬 상자와 남은 암석은?', ['2개, 7개', '3개, 1개', '4개, 0개'], 1, '19 = 6 × 3 + 1이므로 19 // 6은 3, 19 % 6은 1이야.', [('rocks','전체','19'), ('crate','한 상자','6'), ('result','몫·나머지','?')]),
    lesson([
        step('로봇이 기지 문을 열어도 되는지 확인해. 기준은 예시로 20이야.', 'energy = 25', ('battery','energy','25'), ('gate','기준','20')),
        step('if energy >= 20 조건은 참이야. 참이면 들여쓰기된 OPEN을 실행해.', 'if energy >= 20:\n    print("OPEN")', ('battery','energy','25'), ('check','25 >= 20','참'), ('gate','문','OPEN')),
        step('energy가 15이면 조건이 거짓이므로 else 부분을 실행해.', 'else:\n    print("WAIT")', ('battery','energy','15'), ('check','15 >= 20','거짓'), ('gate','문','WAIT')),
    ], 'energy가 정확히 20일 때 energy >= 20은?', ['참', '거짓', '오류'], 0, '>=에는 같다는 뜻도 들어 있어. 20도 기준을 통과해.', [('battery','energy','20'), ('check','>= 20','?')]),
    lesson([
        step('기상 관측기는 온도가 5 미만이면 LOW, 25 이상이면 HIGH로 표시하도록 만들 수 있어.', 't = 28', ('thermo','온도 t','28'), ('text','기준','5 / 25')),
        step('먼저 t < 5를 검사해. 거짓이면 다음 elif 조건으로 넘어가.', 'if t < 5:\n    print("LOW")', ('thermo','t','28'), ('check','28 < 5','거짓'), ('text','다음 검사','elif')),
        step('t >= 25는 참이니까 HIGH를 출력해. 두 조건이 모두 거짓일 때만 else를 실행해.', 'elif t >= 25:\n    print("HIGH")\nelse:\n    print("MID")', ('check','28 >= 25','참'), ('result','출력','HIGH')),
    ], 't = 12라면 위 예시의 출력은?', ['LOW', 'HIGH', 'MID'], 2, '12는 5 미만도, 25 이상도 아니므로 else가 실행돼.', [('thermo','t','12'), ('check','< 5?','거짓'), ('check','>= 25?','거짓'), ('result','출력','?')]),
    lesson([
        step('range(1, 4)는 1, 2, 3을 차례로 만들고, 끝 숫자 4는 제외해.', 'for i in range(1, 4):', ('list','range 값','[1, 2, 3]')),
        step('첫 번째 반복에서 i는 1이야. 로봇이 1번 드론을 발사해.', '    print(i)  # i = 1', ('drone','i','1'), ('result','출력','1')),
        step('두 번째 반복에서는 i가 2, 세 번째에서는 i가 3이 돼.', '    print(i)  # i = 2, 3', ('drone','i','2'), ('drone','i','3'), ('result','출력 순서','1 → 2 → 3')),
        step('range가 끝났으므로 for 반복도 끝나. 같은 코드를 세 번 쓰지 않아도 돼!', '# 반복 종료', ('check','반복 횟수','3'), ('result','완료','1, 2, 3')),
    ], 'range(2, 5)의 숫자는 무엇일까?', ['2, 3, 4', '2, 3, 4, 5', '0, 1, 2, 3, 4'], 0, '시작 숫자 2부터 끝 숫자 5 바로 전까지 나와.', [('list','range(2, 5)','?'), ('drone','끝 숫자','5 제외')]),
    lesson([
        step('1부터 3까지의 추진력을 모두 합해 보자. 합계는 0에서 시작해.', 'total = 0\nfor i in range(1, 4):', ('battery','total','0'), ('list','i의 값','[1, 2, 3]')),
        step('첫 반복: 기존 합계 0에 i=1을 더해 1을 저장해.', '    total += i', ('battery','이전 total','0'), ('op','','+'), ('number','i','1'), ('result','새 total','1')),
        step('두 번째에는 1 + 2 = 3, 세 번째에는 3 + 3 = 6이 돼.', '    total += i  # 반복 실행', ('number','두 번째','1 + 2'), ('number','세 번째','3 + 3'), ('result','total','6')),
        step('반복문 바깥에서 출력하면 최종 합계만 한 번 보여 줘.', 'print(total)', ('battery','최종 합계','6'), ('result','출력','6')),
    ], 'total이 5이고 i가 4이면 total += i 이후 total은?', ['4', '9', '20'], 1, '+=는 기존 값에 새 값을 더해서 다시 저장하는 뜻이야.', [('battery','기존 total','5'), ('number','i','4'), ('result','새 total','?')]),
    lesson([
        step('카운트다운을 2초에서 시작해. while은 조건이 참인 동안 반복해.', 's = 2\nwhile s > 0:', ('clock','s','2'), ('check','s > 0','참')),
        step('2를 출력한 다음 s -= 1로 s를 1로 줄여.', '    print(s)\n    s -= 1', ('clock','출력','2'), ('op','','− 1'), ('clock','다음 s','1')),
        step('1도 출력하고 1을 빼면 0이 돼. 이제 조건이 거짓이라 반복을 멈춰.', '    s -= 1  # 반복', ('clock','출력','1'), ('clock','s','0'), ('check','s > 0','거짓')),
        step('반복문을 빠져나와 마지막 메시지를 출력해.', 'print("GO")', ('result','출력 순서','2, 1, GO')),
    ], 's를 줄이는 코드가 없으면 어떤 문제가 생길 수 있을까?', ['조건이 계속 참이어서 무한 반복', '자동으로 0이 됨', '항상 한 번만 실행'], 0, 'while에서는 조건이 언젠가 거짓이 되도록 값을 바꾸어야 해.', [('clock','s','2'), ('check','s > 0','참'), ('clock','s를 바꾸지 않음','2')]),
    lesson([
        step('광물 번호 9, 4, 7을 순서대로 리스트에 저장해.', 'items = [9, 4, 7]', ('list','items','[9, 4, 7]')),
        step('리스트의 위치(인덱스)는 0부터야. items[0]은 9, items[1]은 4야.', 'print(items[0])', ('list','인덱스 0, 1, 2','[9, 4, 7]'), ('result','첫 번째','9')),
        step('len(items)는 리스트 안에 들어 있는 값의 개수 3을 돌려줘.', 'print(len(items))', ('list','items','[9, 4, 7]'), ('result','개수','3')),
    ], 'items = [5, 8, 2]일 때 items[1]의 값은?', ['5', '8', '2'], 1, '두 번째 원소의 인덱스는 1이므로 8이야.', [('list','items','[5, 8, 2]'), ('result','items[1]','?')]),
    lesson([
        step('예시로 5 이상인 광물의 개수를 세어 보자.', 'items = [3, 5, 8]\ncount = 0', ('list','광물 번호','[3, 5, 8]'), ('number','count','0')),
        step('for로 광물을 하나씩 검사해. 3은 5 미만이라 세지 않아.', 'for v in items:\n    if v >= 5:', ('rocks','v','3'), ('check','3 >= 5','거짓'), ('number','count','0')),
        step('5와 8은 조건을 만족해. 두 번 count += 1을 실행해.', '        count += 1', ('rocks','조건 통과','5, 8'), ('number','count','0 → 1 → 2')),
        step('모두 검사한 뒤 최종 개수 2를 출력해.', 'print(count)', ('result','최종 개수','2')),
    ], '[7, 4, 5, 2]에서 5 이상인 값의 개수는?', ['1', '2', '3'], 1, '7과 5가 조건을 만족해. 개수는 2야.', [('list','광물 번호','[7, 4, 5, 2]'), ('check','값 >= 5','검사'), ('result','개수','?')]),
    lesson([
        step('관제소에서 혼합된 소문자와 대문자를 보냈어.', 'word = "Moon"', ('text','원래 문자열','Moon')),
        step('문자열 뒤에 .upper()를 붙이면 대문자로 바뀐 새 문자열을 만들어.', 'new_word = word.upper()', ('text','문자열','Moon'), ('function','메서드','.upper()'), ('text','새 문자열','MOON')),
        step('새 문자열을 출력하면 대문자만 보여.', 'print(new_word)', ('text','new_word','MOON'), ('result','출력','MOON')),
    ], '"aBc".upper()의 결과는?', ['abc', 'ABC', 'aBc'], 1, '.upper()는 영어 알파벳을 모두 대문자로 바꿔.', [('text','원래 문자열','aBc'), ('function','변환','.upper()'), ('result','결과','?')]),
    lesson([
        step('조종사가 키보드에서 4를 입력해. input()은 입력을 문자열로 읽어.', 'x = input()  # "4"', ('keyboard','키보드','4'), ('text','받은 자료','"4"')),
        step('숫자 계산을 하고 싶으면 int()를 사용해서 정수로 바꿔.', 'n = int(x)', ('text','문자열','"4"'), ('function','변환','int()'), ('number','정수','4')),
        step('정수 4에는 3을 더할 수 있어. 출력 결과는 7이야.', 'print(n + 3)', ('number','n','4'), ('op','','+'), ('number','더할 값','3'), ('result','출력','7')),
    ], 'input()으로 받은 "6"을 정수로 바꾸려면?', ['str(x)', 'int(x)', 'print(x)'], 1, 'int()는 숫자처럼 생긴 문자열을 정수로 변환해.', [('keyboard','입력','6'), ('text','문자열','"6"'), ('result','정수로 변환','?')]),
    lesson([
        step('함수는 한 가지 일을 맡은 작은 수리 장치와 비슷해. double이라는 함수를 만들자.', 'def double(x):', ('function','함수 이름','double'), ('number','입력 자리','x')),
        step('함수는 x에 2를 곱하고 return으로 결과를 돌려줘.', '    return x * 2', ('number','x','값'), ('function','처리','× 2'), ('result','return','계산 결과')),
        step('double(6)으로 호출하면 x가 6이 되고 결과 12가 돌아와.', 'print(double(6))', ('number','입력','6'), ('function','double','× 2'), ('result','출력','12')),
    ], 'double(9)를 호출하면 반환값은?', ['9', '11', '18'], 2, 'double은 입력에 2를 곱하므로 18을 반환해.', [('number','입력','9'), ('function','double','× 2'), ('result','return','?')]),
    lesson([
        step('리스트 [2, 5, 8]에서 짝수인 값만 합해 보자. 합계는 처음에 0이야.', 'values = [2, 5, 8]\ntotal = 0', ('list','values','[2, 5, 8]'), ('battery','total','0')),
        step('for로 값을 하나씩 꺼내고 % 2가 0인지 검사해. 2는 짝수라 더해.', 'for v in values:\n    if v % 2 == 0:', ('number','v','2'), ('check','2 % 2 == 0','참'), ('battery','total','2')),
        step('5는 홀수라 건너뛰고 8은 짝수니까 더해.', '        total += v', ('check','5 % 2','1 → 제외'), ('check','8 % 2','0 → 포함'), ('battery','total','10')),
        step('반복이 끝난 뒤 합계를 출력해. 모든 짝수를 더한 결과는 10이야.', 'print(total)', ('result','짝수의 합','2 + 8 = 10')),
    ], '[1, 4, 7, 6]에서 짝수의 합은?', ['10', '2', '18'], 0, '짝수인 4와 6의 합은 10이야. 개수가 아니라 각각의 값을 더해.', [('list','values','[1, 4, 7, 6]'), ('check','짝수만 고르기','% 2 == 0'), ('result','합계','?')]),
]

LEVEL_NAMES = {'auto': '자동 맞춤', 'beginner': '입문', 'basic': '기본', 'advanced': '도전'}


def recommended_level(passed, history, current_index, mode='auto'):
    if mode != 'auto':
        return mode
    current = [h['ok'] for h in history if h['mission'] == current_index][-3:]
    if len(current) >= 2 and current[-2:] == [False, False]:
        return 'beginner'
    recent = [h['ok'] for h in history[-6:]]
    if len(passed) >= 6 and len(recent) >= 5 and sum(recent) / len(recent) >= 0.8:
        return 'advanced'
    if len(passed) >= 3 and (not recent or sum(recent) / len(recent) >= 0.5):
        return 'basic'
    return 'beginner'


# Real Python execution with a deliberately limited beginner-language subset.
ALLOWED = set(('Module Expr Assign AugAssign AnnAssign Name Load Store Constant List Tuple Dict Set '
               'BinOp UnaryOp BoolOp Compare If IfExp For While Break Continue Pass '
               'Call Attribute Subscript Slice FunctionDef arguments arg Return keyword '
               'Add Sub Mult Div FloorDiv Mod UAdd USub Not And Or Eq NotEq Lt LtE Gt GtE In NotIn '
               'JoinedStr FormattedValue').split())
SAFE_METHODS = {'append', 'pop', 'count', 'index', 'upper', 'lower', 'strip', 'split', 'join', 'replace'}
SAFE_BUILTINS = {name: getattr(__import__('builtins'), name) for name in
                 ('range', 'len', 'sum', 'min', 'max', 'int', 'float', 'str', 'bool', 'abs',
                  'round', 'list', 'tuple', 'enumerate', 'sorted', 'reversed', 'all', 'any')}


class LearningError(Exception):
    pass


class CappedOutput(io.StringIO):
    def write(self, s):
        if self.tell() + len(s) > 12000:
            raise LearningError('출력이 너무 많아. 반복 횟수를 확인해 봐!')
        return super().write(s)


def validate(code):
    if len(code) > 10000:
        raise LearningError('코드가 너무 길어. 10,000자 이내로 작성해 줘.')
    tree = ast.parse(code, '<student>', 'exec')
    for node in ast.walk(tree):
        if type(node).__name__ not in ALLOWED:
            raise LearningError('이번 게임에서 지원하지 않는 문법이야: ' + type(node).__name__)
        if isinstance(node, (ast.Name, ast.arg, ast.FunctionDef)):
            name = getattr(node, 'id', getattr(node, 'arg', getattr(node, 'name', '')))
            if name.startswith('_'):
                raise LearningError('밑줄로 시작하는 이름은 사용할 수 없어.')
        if isinstance(node, ast.Attribute) and node.attr not in SAFE_METHODS:
            raise LearningError('아직 지원하지 않는 메서드야: ' + node.attr)
        if isinstance(node, ast.Constant) and isinstance(node.value, int) and abs(node.value) > 1000000:
            raise LearningError('너무 큰 숫자를 사용하고 있어.')
    return compile(tree, '<student>', 'exec')


def one_test(compiled, inputs):
    data = json.loads(json.dumps(inputs, ensure_ascii=False))
    incoming = iter(data.pop('_stdin', []))
    output = CappedOutput()
    steps = 0
    deadline = time.monotonic() + 0.35

    def fake_input(prompt=''):
        # Prompts are not counted as the submitted answer in this game.
        try:
            return str(next(incoming))
        except StopIteration:
            raise LearningError('입력값을 너무 많이 요청했어.')

    def trace(frame, event, arg):
        nonlocal steps
        if frame.f_code.co_filename == '<student>' and event in ('line', 'call'):
            steps += 1
            if steps > 18000 or time.monotonic() > deadline:
                raise LearningError('반복이 너무 길어! 종료 조건을 확인해 봐.')
        return trace

    env = dict(data)
    env['__builtins__'] = dict(SAFE_BUILTINS, print=print, input=fake_input)
    try:
        with contextlib.redirect_stdout(output):
            sys.settrace(trace)
            try:
                exec(compiled, env, env)
            finally:
                sys.settrace(None)
        return dict(output=output.getvalue().strip(), error='')
    except Exception as exc:
        hints = {NameError: '변수 이름을 확인해 봐.', TypeError: '값의 자료형을 확인해 봐.',
                 ZeroDivisionError: '0으로 나누면 안 돼.', IndexError: '리스트의 위치 번호를 확인해 봐.'}
        return dict(output=output.getvalue().strip(), error=f'{type(exc).__name__}: {exc}\n{hints.get(type(exc), "")}'.strip())


def evaluate(code, tests):
    try:
        compiled = validate(code)
    except SyntaxError as exc:
        return dict(error=f'문법 오류 ({exc.lineno}번째 줄): {exc.msg}\n괄호, 콜론, 들여쓰기를 확인해 봐.', results=[])
    except Exception as exc:
        return dict(error=str(exc), results=[])
    results = []
    for inputs, expected in tests:
        result = one_test(compiled, inputs)
        result['expected'] = expected
        result['ok'] = not result['error'] and result['output'] == expected.strip()
        results.append(result)
    return dict(error='', results=results)


def verify_mission_syntax(code, mission_index):
    """Check the specific skill being practiced, not merely the output."""
    required = {6: (ast.For, 'for 반복문'), 7: (ast.For, 'for 반복문'),
                8: (ast.While, 'while 반복문'), 13: (ast.FunctionDef, 'def 함수 정의')}
    if mission_index not in required:
        return ''
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return ''  # The normal evaluator gives a more useful syntax message.
    node_type, label = required[mission_index]
    if not any(isinstance(node, node_type) for node in ast.walk(tree)):
        return f'이번 미션에서는 {label}를 연습해야 해. 개념을 보고 다시 도전해 봐!'
    if mission_index == 13 and not any(isinstance(node, ast.FunctionDef) and node.name == 'repair' for node in ast.walk(tree)):
        return '이번 미션에서는 repair라는 이름의 함수를 직접 만들어야 해.'
    return ''


def worker():
    request = json.loads(sys.stdin.read())
    print(json.dumps(evaluate(request['code'], request['tests']), ensure_ascii=True))


def self_test():
    assert len(LESSONS) == len(MISSIONS)
    for i, m in enumerate(MISSIONS, 1):
        result = evaluate(m['solution'], m['tests'])
        assert not result['error'] and all(r['ok'] for r in result['results']), (i, result)
        assert not verify_mission_syntax(m['solution'], i-1)
        tutorial = LESSONS[i-1]
        assert len(tutorial['frames']) >= 3 and len(tutorial['choices']) == 3 and 0 <= tutorial['answer'] < 3
    assert not evaluate('print(20)', MISSIONS[1]['tests'])['results'][1]['ok']
    assert evaluate('import os', MISSIONS[0]['tests'])['error']
    assert evaluate('while True:\n    pass', MISSIONS[0]['tests'])['results'][0]['error']
    assert verify_mission_syntax('print(15)', 7)
    assert recommended_level(set(), [], 0) == 'beginner'
    assert recommended_level({0,1,2}, [{'mission': i, 'ok': True} for i in range(3)], 3) == 'basic'
    assert recommended_level(set(range(6)), [{'mission': i, 'ok': True} for i in range(6)], 6) == 'advanced'
    assert recommended_level(set(range(6)), [{'mission': 6, 'ok': False}]*2, 6) == 'beginner'
    print(f'{len(MISSIONS)} missions and lessons passed. Adaptive-level, error and anti-loop tests passed.')


if __name__ == '__main__' and '--worker' in sys.argv:
    worker()
    sys.exit(0)
if __name__ == '__main__' and '--self-test' in sys.argv:
    self_test()
    sys.exit(0)

import tkinter as tk
from tkinter import messagebox


BG = '#0b1326'
PANEL = '#14243b'
EDITOR = '#091425'
EDGE = '#263b55'
TEXT = '#ebf4ff'
MUTED = '#9bb0cb'
ACCENT = '#57dfc3'
GOLD = '#ffd57e'
RED = '#ff929b'
FONT = 'Malgun Gothic'
MONO = 'Consolas'


class LessonWindow:
    """Step-by-step illustrated tutorial, with replay and a concept check."""
    def __init__(self, game, index, level):
        self.game = game
        self.index = index
        self.level = level
        self.lesson = LESSONS[index]
        self.full = False
        self.frames = self.make_frames()
        self.pos = 0
        self.playing = True
        self.phase = 0
        self.frame_start = time.monotonic()
        self.closed = False
        self.quiz_solved = False
        self.window = tk.Toplevel(game.root)
        self.window.title('별빛 탐사대 · 애니메이션 학습실')
        self.window.configure(bg=BG)
        width = min(850, max(680, self.window.winfo_screenwidth() - 70))
        height = min(710, max(610, self.window.winfo_screenheight() - 90))
        self.window.geometry(f'{width}x{height}')
        self.window.minsize(660, 590)
        self.window.transient(game.root)
        self.window.protocol('WM_DELETE_WINDOW', self.close)
        self.build()
        self.show_frame()
        self.window.focus_set()
        self.timer = self.window.after(80, self.tick)

    def make_frames(self):
        frames = self.lesson['frames']
        if self.full or self.level == 'beginner':
            return list(frames) + [None]
        if self.level == 'basic':
            return [frames[0], frames[-1], None]
        return [frames[0], None]

    def build(self):
        g, w = self.game, self.window
        header = tk.Frame(w, bg=BG, padx=18, pady=12)
        header.pack(fill='x')
        g.label(header, '✦ 애니메이션 학습실', 18, ACCENT, BG, True).pack(side='left')
        self.level_text = g.label(header, LEVEL_NAMES[self.level] + ' 설명', 11, GOLD, BG, True)
        self.level_text.pack(side='right')
        body = tk.Frame(w, bg=PANEL, padx=12, pady=10)
        body.pack(fill='both', expand=True, padx=16, pady=(0, 5))
        g.label(body, MISSIONS[self.index]['topic'], 16, TEXT, PANEL, True).pack(anchor='w')
        self.stage_label = g.label(body, '', 10, MUTED, PANEL, True)
        self.stage_label.pack(anchor='w', pady=(2, 6))
        self.canvas = tk.Canvas(body, bg=EDITOR, height=190, bd=0, highlightthickness=0)
        self.canvas.pack(fill='x')
        self.canvas.bind('<Configure>', lambda e: self.draw())
        self.description = g.label(body, '', 11, TEXT, PANEL, wraplength=760, anchor='w')
        self.description.pack(fill='x', pady=(9, 6))
        body.bind('<Configure>', lambda e: self.description.config(wraplength=max(350, e.width-26)))
        self.code_box = tk.Text(body, font=(MONO, 12), height=4, bg=EDITOR, fg=ACCENT, relief='flat', bd=0, padx=10, pady=7, wrap='word')
        self.quiz_box = tk.Frame(body, bg=PANEL)
        self.quiz_buttons = []
        for i in range(3):
            b = g.button(self.quiz_box, '', lambda j=i: self.choose(j))
            b.config(anchor='w', justify='left', pady=5, font=(FONT, 10))
            b.pack(fill='x', pady=2)
            self.quiz_buttons.append(b)
        self.feedback = g.label(self.quiz_box, '', 10, ACCENT, PANEL, wraplength=730, anchor='w')
        self.feedback.pack(fill='x', pady=(4, 0))
        body.bind('<Configure>', lambda e: self.feedback.config(wraplength=max(350, e.width-26)), add='+')

        nav = tk.Frame(w, bg=BG, padx=16, pady=8)
        nav.pack(fill='x', side='bottom')
        self.prev_btn = g.button(nav, '← 이전', lambda: self.go(-1)); self.prev_btn.pack(side='left')
        self.play_btn = g.button(nav, 'Ⅱ 일시정지', self.toggle); self.play_btn.pack(side='left', padx=5)
        self.next_btn = g.button(nav, '다음 →', lambda: self.go(1)); self.next_btn.pack(side='left')
        g.button(nav, '처음부터', self.replay).pack(side='left', padx=5)
        self.full_btn = g.button(nav, '전체 설명', self.use_full); self.full_btn.pack(side='left')
        g.button(nav, '미션으로 돌아가기', self.close, True).pack(side='right')
        if self.level == 'beginner':
            self.full_btn.pack_forget()

    def show_frame(self):
        frame = self.frames[self.pos]
        self.frame_start = time.monotonic()
        self.phase = 0
        self.stage_label.config(text=f'{self.pos+1} / {len(self.frames)}  ·  ' + ('개념 확인 퀴즈' if frame is None else '그림으로 보는 파이썬'))
        self.prev_btn.config(state='normal' if self.pos else 'disabled')
        self.next_btn.config(state='normal' if self.pos < len(self.frames)-1 else 'disabled')
        if frame is None:
            self.playing = False
            self.play_btn.config(state='disabled', text='퀴즈 차례')
            self.code_box.pack_forget()
            self.description.config(text=self.lesson['question'])
            self.quiz_box.pack(fill='both', expand=True)
            self.feedback.config(text='정답을 골라 봐. 틀려도 다시 선택할 수 있어.', fg=MUTED)
            for i, b in enumerate(self.quiz_buttons):
                b.config(text=f'{i+1}.  {self.lesson["choices"][i]}', bg=EDGE, fg=TEXT, state='normal')
        else:
            self.quiz_box.pack_forget()
            self.description.config(text=frame['description'])
            self.game.set_text(self.code_box, frame['code'])
            self.code_box.pack(fill='x')
            self.play_btn.config(state='normal', text='Ⅱ 일시정지' if self.playing else '▶ 재생')
        self.draw()

    def choose(self, choice):
        ok = choice == self.lesson['answer']
        for i, b in enumerate(self.quiz_buttons):
            b.config(bg=ACCENT if ok and i == choice else ('#713a49' if i == choice else EDGE), fg=BG if ok and i == choice else TEXT)
        if ok:
            self.quiz_solved = True
            self.feedback.config(text='정답! ' + self.lesson['explanation'], fg=ACCENT)
            self.game.quiz_passed.add(self.index)
            self.game.store_progress()
            self.game.refresh_buttons()
        else:
            self.feedback.config(text='아쉽지만 다시 생각해 보자. 이전 그림을 다시 볼 수도 있어.', fg=RED)
        self.draw()

    def go(self, delta):
        self.pos = max(0, min(len(self.frames)-1, self.pos+delta))
        self.playing = False
        self.show_frame()

    def toggle(self):
        if self.frames[self.pos] is None:
            return
        self.playing = not self.playing
        self.frame_start = time.monotonic()
        self.play_btn.config(text='Ⅱ 일시정지' if self.playing else '▶ 재생')

    def replay(self):
        self.pos = 0
        self.quiz_solved = False
        self.playing = True
        self.show_frame()

    def use_full(self):
        self.full = True
        self.frames = self.make_frames()
        self.level_text.config(text='전체 입문 설명')
        self.full_btn.pack_forget()
        self.replay()

    def tick(self):
        if self.closed:
            return
        if self.playing:
            self.phase = (self.phase + 1) % 40
            period = 5.2 if self.level == 'beginner' or self.full else 4.6
            if time.monotonic() - self.frame_start >= period and self.pos < len(self.frames)-1:
                self.pos += 1
                self.show_frame()
            else:
                self.draw()
        self.timer = self.window.after(80, self.tick)

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            self.window.after_cancel(self.timer)
        except (tk.TclError, AttributeError):
            pass
        self.game.lesson_popup = None
        self.window.destroy()
        self.game.root.focus_force()

    def draw(self):
        c = self.canvas
        if not c.winfo_exists():
            return
        c.delete('all')
        w, h = max(c.winfo_width(), 300), max(c.winfo_height(), 190)
        frame = self.frames[self.pos]
        cards = self.lesson['cards'] if frame is None else frame['cards']
        count = len(cards)
        rng = random.Random(19)
        for _ in range(32):
            sx, sy = rng.random()*w, rng.random()*h
            c.create_oval(sx, sy, sx+1.8, sy+1.8, fill='#45617e', outline='')
        gap = 20 if count > 3 else 29
        card_w = min(205, (w-28-gap*(count-1))/count)
        total = count*card_w + (count-1)*gap
        start = (w-total)/2
        cy = h/2
        for i, (kind, label, value) in enumerate(cards):
            x0 = start + i * (card_w+gap)
            x1 = x0 + card_w
            if i and cards[i-1][0] != 'op' and kind != 'op':
                xx = x0-gap
                c.create_line(xx+3, cy, x0-3, cy, fill=MUTED, arrow='last', width=2)
                if self.playing:
                    dot = xx+4 + (gap-8)*(self.phase/39)
                    c.create_oval(dot-3, cy-3, dot+3, cy+3, fill=GOLD, outline='')
            if kind == 'op':
                c.create_text((x0+x1)/2, cy, text=value, font=(MONO, 28, 'bold'), fill=GOLD)
                continue
            active = self.playing and (self.phase // max(1, 40//count)) % count == i
            outline = (ACCENT if kind == 'result' else GOLD) if active else EDGE
            c.create_rectangle(x0, 18, x1, h-18, fill=PANEL, outline=outline, width=2 if active else 1)
            c.create_text((x0+x1)/2, 34, text=label, font=(FONT, 9, 'bold'), fill=MUTED, width=card_w-9)
            self.draw_icon(kind, (x0+x1)/2, cy-4, min(68, card_w-15), value)
            value_text = value
            if frame is None and self.quiz_solved and '?' in value:
                # Show the selected answer, while keeping long answers legible.
                value_text = self.lesson['choices'][self.lesson['answer']]
            c.create_text((x0+x1)/2, h-43, text=value_text, font=(FONT, 11, 'bold'),
                          fill=ACCENT if kind == 'result' or self.quiz_solved else TEXT, width=card_w-10)

    def draw_icon(self, kind, x, y, scale, value):
        c = self.canvas
        s = scale / 68
        def pt(a, b): return (x+a*s, y+b*s)
        def rect(a,b,d,e,fill,outline=''):
            c.create_rectangle(*pt(a,b), *pt(d,e), fill=fill, outline=outline, width=2 if outline else 1)
        def oval(a,b,d,e,fill,outline=''):
            c.create_oval(*pt(a,b), *pt(d,e), fill=fill, outline=outline, width=2 if outline else 1)
        def line(coords, fill=TEXT, width=2, **kw):
            c.create_line(*[v for i in range(0, len(coords), 2) for v in pt(coords[i], coords[i+1])], fill=fill, width=width, **kw)
        def word(text, size=18, color=TEXT):
            c.create_text(x,y,text=text,font=(MONO,max(9,int(size*s)),'bold'),fill=color)
        if kind == 'battery':
            rect(-29,-16,25,16,EDITOR,MUTED); rect(26,-7,32,7,MUTED)
            try: amount = max(0,min(100,int(value)))
            except ValueError: amount = 50
            rect(-25,-12,-25+46*amount/100,12,ACCENT)
        elif kind == 'radio':
            rect(-9,-2,9,18,ACCENT); line([0,-2,0,-16],TEXT,3)
            for a in (5, 12, 20):
                c.create_arc(*pt(-a,-17-a), *pt(a,-17+a), start=30, extent=120, style='arc', outline=GOLD, width=2)
        elif kind in ('text','result','number'):
            rect(-30,-20,30,20,EDITOR,ACCENT if kind=='result' else MUTED)
            word('✓' if kind=='result' and value!='?' else ('?' if value=='?' else ('Aa' if kind=='text' else '123')), 18, ACCENT if kind=='result' else GOLD)
        elif kind == 'drone':
            rect(-12,-9,12,9,ACCENT); line([-12,0,-28,-13],MUTED,3); line([12,0,28,-13],MUTED,3)
            line([-35,-13,-21,-13],TEXT,3); line([21,-13,35,-13],TEXT,3); oval(-3,-3,3,3,EDITOR)
        elif kind == 'rocks':
            try: n=max(1,min(9,int(value)))
            except ValueError: n=5
            for i in range(n):
                dx=-20+(i%3)*20; dy=-16+(i//3)*15
                c.create_polygon(*pt(dx-7,dy+5),*pt(dx-4,dy-5),*pt(dx+5,dy-8),*pt(dx+8,dy+1),*pt(dx+3,dy+7),fill=GOLD,outline='#ae8047')
        elif kind == 'crate':
            rect(-25,-16,25,18,'#765b48',GOLD); line([-25,-16,25,18],GOLD); line([25,-16,-25,18],GOLD)
        elif kind == 'gate':
            rect(-23,-23,23,24,EDITOR,MUTED)
            if value=='OPEN':
                rect(-22,-22,-12,22,'#418d87'); rect(12,-22,22,22,'#418d87')
                line([-8,0,9,0],ACCENT,3,arrow='last')
            else:
                rect(-20,-21,20,22,'#3e5974'); line([0,-21,0,22],BG,3); oval(-5,-3,5,4,GOLD)
        elif kind == 'thermo':
            rect(-7,-23,7,10,EDITOR,MUTED); oval(-12,0,12,24,RED,MUTED); rect(-3,-13,3,12,RED)
        elif kind == 'check':
            true=value=='참' or '포함' in value
            false=value=='거짓' or '제외' in value
            oval(-23,-23,23,23,EDITOR,ACCENT if true else RED if false else MUTED)
            if true: line([-12,0,-4,10,13,-11],ACCENT,4)
            elif false: line([-10,-10,10,10],RED,3); line([10,-10,-10,10],RED,3)
            else: word('?',24,GOLD)
        elif kind == 'list':
            try: values=ast.literal_eval(value); values=values if isinstance(values,list) else []
            except (ValueError,SyntaxError): values=[]
            values=values[:4] or ['?','?','?']
            cell=62/len(values)
            for i,item in enumerate(values):
                a=-31+i*cell
                rect(a,-11,a+cell-2,13,EDITOR,ACCENT if i==0 else MUTED)
                c.create_text(*pt(a+cell/2-1,0),text=str(item),fill=TEXT,font=(MONO,max(8,int(10*s)),'bold'))
                c.create_text(*pt(a+cell/2-1,-20),text=str(i),fill=MUTED,font=(MONO,max(7,int(9*s))))
        elif kind == 'clock':
            oval(-24,-24,24,24,EDITOR,MUTED); line([0,0,0,-15],GOLD,3); line([0,0,13,4],ACCENT,3)
        elif kind == 'keyboard':
            rect(-32,-17,32,17,EDITOR,MUTED)
            for a in range(5):
                for b in range(3): rect(-27+a*11,-12+b*9,-19+a*11,-6+b*9,ACCENT if a==2 and b==1 else EDGE)
        elif kind == 'function':
            rect(-31,-21,31,21,EDITOR,ACCENT); word('f(x)',17,ACCENT)
        else:
            word('·',24,GOLD)


class Game:
    def __init__(self, root):
        self.root = root
        self.root.title('STAR CODE | 별빛 탐사대')
        self.root.geometry('1230x790')
        self.root.minsize(980, 680)
        self.root.configure(bg=BG)
        self.progress_file = Path.home() / '.star_code_progress.json'
        self.passed, self.drafts = set(), {}
        self.history = []
        self.lesson_seen, self.quiz_passed = set(), set()
        self.skill_mode = 'auto'
        self.lesson_popup = None
        self.pending_lesson = None
        self.index = 0
        self.busy = False
        self.result_queue = queue.Queue()
        self.celebrating = False
        self.rocket_frame = 0
        self.load_progress()
        self.index = next((i for i in range(len(MISSIONS)) if i not in self.passed), 0)
        self.build()
        self.select_mission(self.index, initial=True)
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.root.bind('<Control-Return>', lambda e: self.run())

    def load_progress(self):
        try:
            data = json.loads(self.progress_file.read_text(encoding='utf-8'))
            self.passed = {i for i in data.get('passed', []) if isinstance(i, int) and 0 <= i < len(MISSIONS)}
            self.drafts = {int(k): v for k, v in data.get('drafts', {}).items() if k.isdigit() and isinstance(v, str)}
            self.history = [h for h in data.get('history', []) if isinstance(h, dict) and
                            isinstance(h.get('mission'), int) and 0 <= h['mission'] < len(MISSIONS) and isinstance(h.get('ok'), bool)][-80:]
            self.lesson_seen = {i for i in data.get('lesson_seen', []) if isinstance(i, int) and 0 <= i < len(MISSIONS)}
            self.quiz_passed = {i for i in data.get('quiz_passed', []) if isinstance(i, int) and 0 <= i < len(MISSIONS)}
            mode = data.get('skill_mode', 'auto')
            self.skill_mode = mode if mode in LEVEL_NAMES else 'auto'
        except (OSError, ValueError, TypeError):
            pass

    def store_progress(self):
        try:
            self.progress_file.write_text(json.dumps({'passed': sorted(self.passed), 'drafts': self.drafts,
                'history': self.history, 'lesson_seen': sorted(self.lesson_seen), 'quiz_passed': sorted(self.quiz_passed),
                'skill_mode': self.skill_mode}, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass

    def remember(self):
        self.drafts[self.index] = self.code.get('1.0', 'end-1c')
        self.store_progress()

    def close(self):
        self.remember()
        if self.lesson_popup:
            self.lesson_popup.close()
        self.root.destroy()

    def effective_level(self):
        return recommended_level(self.passed, self.history, self.index, self.skill_mode)

    def change_skill(self, label):
        self.skill_mode = next((key for key, val in LEVEL_NAMES.items() if val == label), 'auto')
        self.store_progress()
        self.refresh_buttons()

    def record_attempt(self, success):
        self.history.append({'mission': self.index, 'ok': bool(success)})
        self.history = self.history[-80:]
        self.store_progress()
        self.refresh_buttons()

    def label(self, parent, text='', size=11, color=TEXT, bg=PANEL, bold=False, **kwargs):
        return tk.Label(parent, text=text, font=(FONT, size, 'bold' if bold else 'normal'), fg=color,
                        bg=bg, justify='left', **kwargs)

    def button(self, parent, text, action, primary=False, **kwargs):
        return tk.Button(parent, text=text, command=action, font=(FONT, 10, 'bold'),
                         bg=ACCENT if primary else EDGE, fg=BG if primary else TEXT,
                         activebackground='#96ffe8' if primary else '#3d5571', activeforeground=BG if primary else TEXT,
                         relief='flat', cursor='hand2', bd=0, padx=12, pady=8, **kwargs)

    def build(self):
        top = tk.Frame(self.root, bg=BG, padx=20, pady=12)
        top.pack(fill='x')
        self.label(top, '✦ STAR CODE', 23, ACCENT, BG, True).pack(side='left')
        self.label(top, '  별빛 탐사대', 14, TEXT, BG, True).pack(side='left')
        self.stats = self.label(top, '', 12, GOLD, BG, True)
        self.stats.pack(side='right')
        self.button(top, '초기화', self.reset_progress).pack(side='right', padx=15)
        self.skill_var = tk.StringVar(value=LEVEL_NAMES[self.skill_mode])
        skill_menu = tk.OptionMenu(top, self.skill_var, *LEVEL_NAMES.values(), command=self.change_skill)
        skill_menu.config(font=(FONT, 10, 'bold'), fg=TEXT, bg=EDGE, activebackground='#3d5571',
                          activeforeground=TEXT, relief='flat', bd=0, highlightthickness=0, padx=5, pady=4)
        skill_menu['menu'].config(bg=PANEL, fg=TEXT, font=(FONT, 10), activebackground=EDGE, activeforeground=ACCENT)
        skill_menu.pack(side='right')
        self.skill_label = self.label(top, '', 10, ACCENT, BG, True)
        self.skill_label.pack(side='right', padx=8)

        wrap = tk.Frame(self.root, bg=BG, padx=16, pady=2)
        wrap.pack(fill='both', expand=True)
        wrap.grid_columnconfigure(1, weight=1)
        wrap.grid_rowconfigure(0, weight=1)
        sidebar = tk.Frame(wrap, bg=PANEL, width=226, padx=10, pady=12)
        sidebar.grid(row=0, column=0, sticky='nsw', padx=(0, 12))
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        self.label(sidebar, '탐사 미션', 14, TEXT, PANEL, True).grid(row=0, column=0, sticky='w', padx=5)
        self.label(sidebar, '미션을 선택해 출발하자!', 9, MUTED).grid(row=1, column=0, sticky='w', padx=5, pady=(0, 10))
        listbox_frame = tk.Frame(sidebar, bg=PANEL)
        listbox_frame.grid(row=2, column=0, sticky='nsew')
        sidebar.grid_rowconfigure(2, weight=1)
        self.mission_canvas = tk.Canvas(listbox_frame, bg=PANEL, bd=0, highlightthickness=0, width=200)
        scrollbar = tk.Scrollbar(listbox_frame, orient='vertical', command=self.mission_canvas.yview)
        self.mission_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.mission_canvas.pack(side='left', fill='both', expand=True)
        self.mission_list = tk.Frame(self.mission_canvas, bg=PANEL)
        list_window = self.mission_canvas.create_window((0, 0), window=self.mission_list, anchor='nw')
        self.mission_list.bind('<Configure>', lambda e: self.mission_canvas.configure(scrollregion=self.mission_canvas.bbox('all')))
        self.mission_canvas.bind('<Configure>', lambda e: self.mission_canvas.itemconfig(list_window, width=e.width))
        self.mission_buttons = []
        for i, m in enumerate(MISSIONS):
            btn = tk.Button(self.mission_list, text='', command=lambda j=i: self.select_mission(j), font=(FONT, 10),
                            anchor='w', justify='left', wraplength=158, bd=0, relief='flat', cursor='hand2', padx=9, pady=8,
                            activebackground=EDGE, activeforeground=TEXT)
            btn.pack(fill='x', pady=2)
            btn.bind('<MouseWheel>', lambda e: self.mission_canvas.yview_scroll(-int(e.delta / 120), 'units'))
            self.mission_buttons.append(btn)
        self.mission_canvas.bind('<MouseWheel>', lambda e: self.mission_canvas.yview_scroll(-int(e.delta/120), 'units'))

        main = tk.Frame(wrap, bg=BG)
        main.grid(row=0, column=1, sticky='nsew')
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(3, weight=1)

        self.space = tk.Canvas(main, bg=EDITOR, height=124, bd=0, highlightthickness=0)
        self.space.grid(row=0, column=0, sticky='ew')
        self.space.bind('<Configure>', lambda e: self.draw_space())

        task_area = tk.Frame(main, bg=PANEL, padx=14, pady=10)
        task_area.grid(row=1, column=0, sticky='ew', pady=(10, 0))
        self.title = self.label(task_area, '', 17, TEXT, PANEL, True, anchor='w')
        self.title.pack(fill='x')
        self.task = self.label(task_area, '', 11, TEXT, PANEL, anchor='w', wraplength=760)
        self.task.pack(fill='x', pady=(3, 0))
        task_area.bind('<Configure>', lambda e: self.task.configure(wraplength=max(220, e.width-30)))

        controls = tk.Frame(main, bg=BG, pady=9)
        controls.grid(row=2, column=0, sticky='ew')
        self.button(controls, '▶ 그림·애니메이션', self.show_concept, True).pack(side='left')
        self.button(controls, '힌트', self.show_hint).pack(side='left', padx=7)
        self.button(controls, '코드 다시 쓰기', self.reset_code).pack(side='left')
        self.run_btn = self.button(controls, '▶ 실행 · 검사', self.run, True)
        self.run_btn.pack(side='right')
        self.next_btn = self.button(controls, '다음 미션 →', self.next_mission)
        self.next_btn.pack(side='right', padx=7)

        panels = tk.Frame(main, bg=BG)
        panels.grid(row=3, column=0, sticky='nsew')
        panels.grid_rowconfigure(0, weight=1)
        panels.grid_columnconfigure(0, weight=3, uniform='content')
        panels.grid_columnconfigure(1, weight=2, uniform='content')
        editor_panel = tk.Frame(panels, bg=PANEL, padx=11, pady=9)
        editor_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 6))
        self.label(editor_panel, 'Python 코드', 12, ACCENT, PANEL, True).pack(anchor='w')
        self.label(editor_panel, '직접 입력 · Tab으로 들여쓰기 · Ctrl+Enter 실행', 9, MUTED).pack(anchor='w', pady=(2, 8))
        editor_area = tk.Frame(editor_panel, bg=EDITOR)
        editor_area.pack(fill='both', expand=True)
        editor_scroll = tk.Scrollbar(editor_area)
        editor_scroll.pack(side='right', fill='y')
        self.code = tk.Text(editor_area, font=(MONO, 14), bg=EDITOR, fg=TEXT, insertbackground=ACCENT,
                            selectbackground='#315579', selectforeground=TEXT, undo=True, padx=10, pady=10,
                            relief='flat', bd=0, wrap='none', yscrollcommand=editor_scroll.set, tabs=('36p',))
        self.code.pack(fill='both', expand=True)
        editor_scroll.config(command=self.code.yview)
        self.code.bind('<Tab>', self.indent)
        self.code.bind('<Return>', self.auto_indent)
        self.code.bind('<Shift-Tab>', self.unindent)
        self.code.bind('<KeyRelease>', self.highlight)
        self.code.tag_configure('comment', foreground='#6d9d9d')
        self.code.tag_configure('keyword', foreground='#e4a8ff')
        self.code.tag_configure('string', foreground='#ffd57e')
        self.code.tag_configure('builtin', foreground=ACCENT)

        right = tk.Frame(panels, bg=PANEL, padx=11, pady=9)
        right.grid(row=0, column=1, sticky='nsew', padx=(6, 0))
        self.label(right, '예시 입력과 목표', 12, GOLD, PANEL, True).pack(anchor='w')
        self.example = tk.Text(right, font=(MONO, 11), bg=EDITOR, fg=TEXT, height=6, relief='flat', bd=0, padx=8, pady=7, wrap='word')
        self.example.pack(fill='x', pady=(6, 9))
        self.example.configure(state='disabled')
        self.label(right, '실행 결과', 12, ACCENT, PANEL, True).pack(anchor='w')
        result_area = tk.Frame(right, bg=EDITOR)
        result_area.pack(fill='both', expand=True, pady=(6, 0))
        result_scroll = tk.Scrollbar(result_area)
        result_scroll.pack(side='right', fill='y')
        self.output = tk.Text(result_area, font=(FONT, 11), bg=EDITOR, fg=TEXT, relief='flat', bd=0,
                              padx=9, pady=8, wrap='word', yscrollcommand=result_scroll.set, height=7)
        self.output.pack(fill='both', expand=True)
        result_scroll.config(command=self.output.yview)
        self.output.tag_configure('good', foreground=ACCENT)
        self.output.tag_configure('bad', foreground=RED)
        self.output.configure(state='disabled')
        self.status = self.label(self.root, '실제 파이썬으로 코드를 실행하는 오프라인 학습 게임', 9, MUTED, BG)
        self.status.pack(fill='x', anchor='w', padx=20, pady=7)

    def reset_progress(self):
        if self.busy:
            return
        if messagebox.askyesno('진행 초기화', '모든 미션 완료 기록과 작성한 코드를 지울까?'):
            self.passed.clear()
            self.drafts.clear()
            self.history.clear()
            self.lesson_seen.clear()
            self.quiz_passed.clear()
            self.store_progress()
            self.select_mission(0, initial=True)

    def refresh_buttons(self):
        for i, (button, m) in enumerate(zip(self.mission_buttons, MISSIONS)):
            mark = '✓' if i in self.passed else '○'
            current = i == self.index
            button.config(text=f'{mark}  {i+1:02d}  {m["title"]}\n      {m["planet"]}',
                          bg=EDGE if current else PANEL, fg=ACCENT if i in self.passed else TEXT)
        self.stats.config(text=f'✦ {len(self.passed)*100:,} XP    |    {len(self.passed)}/{len(MISSIONS)} 완료')
        self.skill_label.config(text='설명: ' + LEVEL_NAMES[self.effective_level()])
        self.next_btn.config(state='normal' if self.index in self.passed and self.index < len(MISSIONS)-1 else 'disabled')
        self.status.config(text=f'{MISSIONS[self.index]["planet"]} · {len(MISSIONS[self.index]["tests"])}가지 테스트 · 개념 퀴즈 {len(self.quiz_passed)}/{len(MISSIONS)} 완료 · 실력 설정은 상단 메뉴')

    def select_mission(self, index, initial=False):
        if self.busy or not 0 <= index < len(MISSIONS):
            return
        if self.lesson_popup:
            self.lesson_popup.close()
        if self.pending_lesson:
            self.root.after_cancel(self.pending_lesson)
            self.pending_lesson = None
        if not initial:
            self.remember()
        self.index = index
        self.celebrating = False
        m = MISSIONS[index]
        self.title.config(text=f'{index+1:02d}. {m["title"]}   |   {m["topic"]}')
        self.task.config(text=m['task'])
        self.code.delete('1.0', 'end')
        self.code.insert('1.0', self.drafts.get(index, m['starter']))
        self.code.edit_reset()
        self.code.mark_set('insert', 'end-1c')
        self.highlight()
        inputs, expected = m['tests'][0]
        lines = []
        for key, value in inputs.items():
            if key == '_stdin':
                lines.append('input() 입력: ' + ', '.join(map(str, value)))
            else:
                lines.append(f'{key} = {value!r}')
        self.set_text(self.example, ('\n'.join(lines) if lines else '(입력값 없음)') + '\n\n목표 출력:\n' + expected)
        self.set_text(self.output, '코드를 입력하고 실행 버튼을 눌러 봐!')
        self.refresh_buttons()
        self.draw_space()
        self.status.config(text=f'{m["planet"]} · {len(m["tests"])}가지 테스트 · 개념 퀴즈 {len(self.quiz_passed)}/{len(MISSIONS)} 완료 · 실력 설정은 상단 메뉴')
        if self.effective_level() == 'beginner' and index not in self.lesson_seen and index not in self.passed:
            self.pending_lesson = self.root.after(350, lambda j=index: self.auto_lesson(j))

    def auto_lesson(self, index):
        self.pending_lesson = None
        if self.index == index and not self.busy and not self.lesson_popup and index not in self.lesson_seen and self.effective_level() == 'beginner':
            self.show_concept()

    def next_mission(self):
        if self.index in self.passed and self.index < len(MISSIONS)-1:
            self.select_mission(self.index+1)

    def set_text(self, widget, content, tag=None):
        widget.config(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('1.0', content, tag if tag else ())
        widget.config(state='disabled')

    def show_concept(self):
        if self.lesson_popup:
            self.lesson_popup.window.lift()
            self.lesson_popup.window.focus_force()
            return
        self.lesson_seen.add(self.index)
        self.store_progress()
        self.lesson_popup = LessonWindow(self, self.index, self.effective_level())

    def show_hint(self):
        m = MISSIONS[self.index]
        level = self.effective_level()
        if level == 'beginner':
            hint = m['concept'] + '\n\n실전 힌트: ' + m['hint']
        elif level == 'basic':
            hint = m['hint']
        else:
            hint = '스스로 생각해 보기:\n' + LESSONS[self.index]['question'] + '\n\n어렵다면 그림·애니메이션에서 전체 설명을 볼 수 있어.'
        messagebox.showinfo(LEVEL_NAMES[level] + ' 탐사 힌트', hint)

    def reset_code(self):
        if self.busy:
            return
        if messagebox.askyesno('코드 초기화', '이 미션에서 작성한 코드를 처음 상태로 되돌릴까?'):
            self.code.delete('1.0', 'end')
            self.code.insert('1.0', MISSIONS[self.index]['starter'])
            self.highlight()

    def indent(self, event=None):
        self.code.insert('insert', '    ')
        self.highlight()
        return 'break'

    def unindent(self, event=None):
        line = self.code.index('insert').split('.')[0]
        prefix = self.code.get(f'{line}.0', f'{line}.4')
        if prefix.startswith('    '):
            self.code.delete(f'{line}.0', f'{line}.4')
        return 'break'

    def auto_indent(self, event=None):
        current = self.code.get('insert linestart', 'insert')
        n = len(current) - len(current.lstrip(' '))
        if current.rstrip().endswith(':'):
            n += 4
        self.code.insert('insert', '\n' + ' ' * n)
        self.highlight()
        return 'break'

    def highlight(self, event=None):
        import re
        for tag in ('comment', 'keyword', 'string', 'builtin'):
            self.code.tag_remove(tag, '1.0', 'end')
        patterns = [('keyword', r'\b(if|elif|else|for|in|while|def|return|break|continue|and|or|not|True|False)\b'),
                    ('builtin', r'\b(print|range|len|sum|min|max|int|str|input|enumerate|float|list|abs)\b'),
                    ('string', r'"[^"\n]*"|\'[^\'\n]*\''), ('comment', r'#[^\n]*')]
        for tag, pattern in patterns:
            for matched in re.finditer(pattern, self.code.get('1.0', 'end-1c')):
                self.code.tag_add(tag, f'1.0+{matched.start()}c', f'1.0+{matched.end()}c')

    def draw_space(self):
        c = self.space
        c.delete('all')
        w, h = max(c.winfo_width(), 150), max(c.winfo_height(), 124)
        rng = random.Random(8)
        for _ in range(85):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            r = rng.choice([0.7, 0.9, 1.3])
            c.create_oval(x-r, y-r, x+r, y+r, fill=rng.choice(['#768eae','#afcbe0','#435e7a']), outline='')
        c.create_text(18, 17, text='탐사 경로', font=(FONT, 10, 'bold'), fill=MUTED, anchor='w')
        c.create_text(w-18, 17, text=MISSIONS[self.index]['planet'], font=(FONT, 11, 'bold'), fill=ACCENT, anchor='e')
        x0, x1, y = 34, w-34, h-43
        c.create_line(x0, y, x1, y, fill=EDGE, width=2, dash=(4, 5))
        for i in range(len(MISSIONS)):
            x = x0 + (x1-x0)*i/(len(MISSIONS)-1)
            color = ACCENT if i in self.passed else '#45617e'
            r = 7 if i == self.index else 4
            c.create_oval(x-r, y-r, x+r, y+r, fill=color, outline=GOLD if i == self.index else '', width=2)
            c.create_text(x, y+17, text=str(i+1), fill=TEXT if i == self.index else MUTED, font=(MONO, 8))
        x = x0 + (x1-x0)*self.index/(len(MISSIONS)-1)
        rocket_y = y - 25 - (self.rocket_frame if self.celebrating else 0)
        self.rocket(c, x, rocket_y)
        if self.celebrating:
            c.create_text(w/2, 41, text='MISSION CLEAR!  +100 XP', font=(MONO, 16, 'bold'), fill=GOLD)

    def rocket(self, c, x, y):
        c.create_polygon(x-4,y+10, x,y+24, x+4,y+10, fill='#ffb563', outline='')
        c.create_polygon(x-9,y+9,x-13,y+14,x-7,y-1, fill='#3caeac', outline='')
        c.create_polygon(x+9,y+9,x+13,y+14,x+7,y-1, fill='#3caeac', outline='')
        c.create_polygon(x,y-19,x+9,y-4,x+8,y+10,x-8,y+10,x-9,y-4, fill='#d9f3fa', outline='#74aab5', width=1)
        c.create_oval(x-4,y-7,x+4,y+1, fill='#4074a3', outline='#9dd5ee')

    def animate(self, frame=0):
        if not self.celebrating:
            return
        self.rocket_frame = int(25 * (1 - abs(frame-12)/12)) if frame <= 24 else 0
        self.draw_space()
        if frame < 24:
            self.root.after(40, lambda: self.animate(frame+1))
        else:
            self.celebrating = False
            self.draw_space()

    def run(self):
        if self.busy:
            return 'break'
        code = self.code.get('1.0', 'end-1c')
        if not code.strip() or all(not line.strip() or line.lstrip().startswith('#') for line in code.splitlines()):
            self.set_text(self.output, '먼저 파이썬 코드를 작성해 줘!', 'bad')
            return 'break'
        requirement = verify_mission_syntax(code, self.index)
        if requirement:
            self.set_text(self.output, requirement, 'bad')
            self.record_attempt(False)
            return 'break'
        self.remember()
        self.busy = True
        self.run_btn.config(state='disabled', text='검사 중...')
        self.set_text(self.output, '탐사선이 코드를 실행하고 있어...')
        tests = MISSIONS[self.index]['tests']

        def check():
            try:
                request = json.dumps({'code': code, 'tests': tests}, ensure_ascii=True).encode('utf-8')
                kwargs = {'creationflags': subprocess.CREATE_NO_WINDOW} if sys.platform.startswith('win') else {}
                proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker'],
                                      input=request, capture_output=True, timeout=5, **kwargs)
                if proc.returncode:
                    raise LearningError('코드 실행 중 문제가 생겼어. 코드를 다시 확인해 줘.')
                result = json.loads(proc.stdout.decode('utf-8'))
            except subprocess.TimeoutExpired:
                result = {'error': '코드가 너무 오래 실행됐어. 반복문의 종료 조건을 확인해 봐!', 'results': []}
            except Exception as exc:
                result = {'error': str(exc), 'results': []}
            self.result_queue.put(result)

        threading.Thread(target=check, daemon=True).start()
        self.root.after(70, self.poll)
        return 'break'

    def poll(self):
        try:
            result = self.result_queue.get_nowait()
        except queue.Empty:
            self.root.after(70, self.poll)
            return
        self.busy = False
        self.run_btn.config(state='normal', text='▶ 실행 · 검사')
        if result['error']:
            self.set_text(self.output, result['error'], 'bad')
            self.record_attempt(False)
            return
        results = result['results']
        success = bool(results) and all(r['ok'] for r in results)
        self.output.config(state='normal')
        self.output.delete('1.0', 'end')
        self.output.insert('end', f'{sum(r["ok"] for r in results)}/{len(results)} 테스트 통과\n\n', 'good' if success else 'bad')
        for i, r in enumerate(results):
            self.output.insert('end', f'[{i+1}] ' + ('통과 ✓\n' if r['ok'] else '다시 도전\n'), 'good' if r['ok'] else 'bad')
            if i == 0 or not r['ok']:
                inputs = MISSIONS[self.index]['tests'][i][0]
                if inputs:
                    self.output.insert('end', f'입력: {inputs}\n')
                self.output.insert('end', '출력:\n' + (r['output'] or '(출력 없음)') + '\n')
                if not r['ok']:
                    self.output.insert('end', '목표:\n' + r['expected'] + '\n')
                if r['error']:
                    self.output.insert('end', r['error'] + '\n', 'bad')
            self.output.insert('end', '\n')
        if success:
            is_new = self.index not in self.passed
            self.passed.add(self.index)
            self.store_progress()
            self.output.insert('end', '미션 성공! ' + ('100 XP 획득!' if is_new else '완벽하게 다시 성공했어!') + '\n', 'good')
            if len(self.passed) == len(MISSIONS):
                self.output.insert('end', '축하해! 별빛 탐사대의 모든 임무를 완수했어!\n', 'good')
            self.refresh_buttons()
            self.celebrating = True
            self.animate()
        else:
            self.output.insert('end', '틀린 테스트의 입력과 목표를 비교해 봐. 힌트도 볼 수 있어.\n')
            if self.skill_mode == 'auto' and self.effective_level() != 'beginner' and len(self.history) and not self.history[-1]['ok'] and self.history[-1]['mission'] == self.index:
                self.output.insert('end', '설명 난이도가 입문으로 조정돼. 그림·애니메이션을 눌러 다시 배워 보자.\n', 'good')
        self.output.config(state='disabled')
        self.record_attempt(success)


def main():
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == '__main__':
    main()
