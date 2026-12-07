# 세우 SLK-TS100 맥용 영수증 프린터 드라이버 | SEWOO SLK-TS100 macOS Receipt Printer Driver

한국어 | [English](README_en.md)

**[Mac 설치 파일 다운로드 (.pkg)](https://github.com/YoonBoorue/sewoo-slk-ts100-macos/releases/latest/download/SEWOO-SLK-TS100-macOS.pkg)**

Intel Mac과 Apple Silicon Mac에서 같은 파일을 사용합니다. 일반 앱에서 인쇄할 때는 Xcode, Python, 터미널이 필요하지 않습니다.

USB로 연결한 **SEWOO SLK-TS100**에서 한글, 도형, 이미지를 80 mm 감열지에 인쇄하는 비공식 오픈소스 드라이버입니다. 203 dpi에서 576도트 폭을 사용합니다. 미리보기 등 Mac 앱에서는 일반 인쇄 창으로, 자체 프로그램에서는 Python으로 사용할 수 있습니다.

| 사용 목적 | 시작할 곳 |
| --- | --- |
| PDF나 문서를 열고 ⌘P로 인쇄 | [Mac에 프린터 추가](#install) |
| 내 프로그램에서 이미지를 영수증으로 인쇄 | [Python 연동](#python) |
| 프린터가 보이지 않거나 출력이 멈춤 | [문제 해결](#help) |

**검증 범위**  iMac과 SLK-TS100 실기에서 확인한 부분은 이미지 직접 출력과 연속 영수증 절삭입니다. 일반 앱용 CUPS 필터는 이 출력 방식을 Mac 인쇄 창에서도 사용할 수 있게 구현했습니다. 저장소의 macOS 테스트는 PDF 변환과 출력 명령을 검사합니다. 일반 앱에서 실제 감열지까지 나오는 과정은 별도 현장 확인 대상입니다. 다른 SEWOO 모델, 네트워크 연결 및 58 mm 롤은 검증 대상에서 제외했습니다.

<a id="install"></a>
## 1. Mac에 프린터 추가

1. 프린터의 USB 데이터 포트와 Mac을 연결하고 프린터 전원을 켭니다.
2. 위의 **Mac 설치 파일 다운로드**를 누릅니다. 다운로드 폴더에서 `SEWOO-SLK-TS100-macOS.pkg`를 두 번 클릭하고 **계속 → 설치**를 누른 뒤 Mac 관리자 인증을 진행합니다. 이 릴리스는 Apple Developer ID 서명과 공증이 없어 macOS가 설치 확인을 요청할 수 있습니다. 확인되지 않은 개발자 경고가 나오면 릴리스 출처를 확인하고 Apple의 안내를 참고하세요. [Apple 설치 보안 안내](https://support.apple.com/ko-kr/102445)

3. **시스템 설정 → 프린터 및 스캐너 → 프린터 추가**를 엽니다. 구형 macOS에서는 **시스템 환경설정 → 프린터 및 스캐너 → +**입니다. USB 장치가 `Receipt Printer`처럼 표시될 수도 있습니다.
4. USB 프린터를 선택하고 이름에 **SEWOO_SLK_TS100_Open**을 입력합니다. **사용 → 소프트웨어 선택…**에서 `SLK-TS100 Open`을 찾아 선택합니다. 목록에 없으면 **사용 → 기타…**를 선택한 뒤 파일 선택 창에서 **⌘⇧G**를 눌러 아래 경로를 입력합니다. PPD를 선택한 뒤 **추가**를 누릅니다.

   ```text
   /Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd
   ```

5. 미리보기에서 PDF를 열고 **⌘P → SEWOO_SLK_TS100_Open → 용지 크기 80 x 150 mm 또는 80 x 297 mm → 인쇄**를 선택합니다. A4 원고라면 **크기에 맞게 조절**을 선택한 뒤 인쇄 미리보기에서 양옆이 들어오는지 확인하세요. 여러 페이지는 내용이 있는 페이지마다 한 번씩 자릅니다.

첫 시험에는 **80 x 150 mm**를 선택하세요. 모델명 아래에 두 가로선이 서로 떨어져 찍히고 용지가 한 번 잘리면 됩니다. [시험용 PDF 다운로드](https://github.com/YoonBoorue/sewoo-slk-ts100-macos/releases/latest/download/TS100-test.pdf)

**터미널에서 등록하는 경우**  `/usr/sbin/lpinfo -v`에서 해당 프린터의 `usb://` 주소 전체를 복사합니다. 아래 작은따옴표 안을 복사한 실제 주소로 바꾸세요. 이미 같은 이름의 대기열이 있다면 다른 이름을 선택하세요.

```sh
sudo /usr/sbin/lpadmin -p SEWOO_SLK_TS100_Open -E \
  -v '여기에 실제 usb:// 주소를 붙여넣으세요' \
  -P /Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd \
  -o printer-is-shared=false
/usr/bin/lp -d SEWOO_SLK_TS100_Open -o media=Roll80x150 ~/Downloads/TS100-test.pdf
```

이 방식은 서드파티 PPD와 CUPS 필터를 지원하는 macOS용입니다. 패키지는 `/Library/Printers`에 필터와 프린터 설명 파일(PPD)을 설치합니다. macOS 15에서 패키지 설치와 PDF 변환을 자동 검증합니다. [CUPS 래스터 드라이버](https://www.cups.org/doc/raster-driver.html), [CUPS 프린터 등록 옵션](https://www.cups.org/doc/man-lpadmin.html)

<a id="python"></a>
## 2. Python 연동

앱에 `ts100.py`를 복사합니다. 직접 출력에는 Python 3 표준 라이브러리와 실제 SLK-TS100을 가리키는 로컬 USB 인쇄 대기열이 필요합니다. 기존 대기열 `SEWOO_SLK_TS100`도 사용할 수 있습니다. `lpstat -v`로 대기열 이름을 확인하세요. 이 경로만 쓸 때는 위의 네이티브 필터 설치를 생략할 수 있습니다.

아래 코드는 별도 패키지 없이 두 개의 검은 선을 그려 실제 영수증 한 장을 인쇄합니다.

```python
from ts100 import WIDTH, print_raster

height = 120
stride = WIDTH // 8
bits = bytearray([255]) * (height * stride)
for y in (30, 31, 64, 65):
    start = y * stride + 8
    bits[start:start + 48] = bytes(48)

print(print_raster(bytes(bits), height, queue="SEWOO_SLK_TS100_Open"))
```

기존 PNG를 인쇄하려면 Pillow에서 흰 바탕의 576픽셀 폭 이미지를 1비트로 변환해 넘길 수 있습니다.

```python
from PIL import Image
from ts100 import print_raster

with Image.open("receipt.png") as src:
    rgba = src.convert("RGBA")
    page = Image.new("RGB", rgba.size, "white")
    page.paste(rgba, mask=rgba.getchannel("A"))
    if page.width != 576:
        raise ValueError("원고를 576픽셀 폭으로 준비하세요.")
    mono = page.convert("L").point(lambda p: 255 if p >= 128 else 0, mode="1")
    print(print_raster(mono.tobytes(), mono.height, queue="SEWOO_SLK_TS100_Open"))
```

입력은 행 우선, 상위 비트부터, 흰색 1, 검은색 0입니다. 폭은 576픽셀, 높이는 80~100,000행입니다. 외부 프로그램에서 직접 전송하려면 `ts100_strip(bits, height, 16)`으로 바이트만 얻을 수 있습니다. `print_raster`는 완성한 바이트를 `lp -o raw`로 한 번 제출하고 CUPS의 작업 접수 메시지를 반환합니다. 종이 출력 완료는 프린터에서 확인하세요. 일반 PDF는 위 1절처럼 일반 인쇄로 보냅니다.

## 3. 획 간격과 절삭 여백

한글을 포함한 모든 콘텐츠를 픽셀로 처리합니다. 맨 앞과 맨 뒤의 연속된 빈 행은 제거하고, 첫 검은 행과 마지막 검은 행 사이의 흰 부분은 그대로 인코딩합니다. 예를 들어 두 가로선 사이가 비어 있어도 그 간격이 이미지 안에 남습니다. 24행 단위 이미지와 밴드 이송 명령을 보내고, 마지막 밴드의 빈 패딩을 고려해 절삭 전 용지를 이송합니다.

기본 앞 여백은 약 3 mm, 뒤 절삭 여백은 16 mm입니다. 두 값 모두 **종이가 나오는 방향** 기준입니다. Python 호출에서 `cut_margin_mm=8`부터 `32`까지 정수로 바꿀 수 있습니다. 일반 앱용 필터는 16 mm를 사용합니다. 빈 페이지만 있는 일반 문서는 용지를 자르지 않습니다. 계조가 있는 이미지는 흑백 임계값으로 변환하므로 글자, 로고, 선화에 적합합니다.

<a id="help"></a>
## 4. 문제 해결과 제거

| 증상 | 확인할 내용 |
| --- | --- |
| 추가 목록에 장치가 없음 | 시스템 정보 앱에서 **하드웨어 → USB**를 엽니다. 프린터 USB선을 뺐다가 다시 꽂고 앱을 다시 열어 새 항목을 확인합니다. 변화가 없으면 프린터 쪽 USB 데이터 포트, 전원, 케이블부터 확인하세요. |
| 일반 앱에서 필터 오류 | 설치 프로그램이 완료되었는지, 프린터 추가 때 선택한 모델이 **SEWOO SLK-TS100 Open**인지 확인합니다. |
| 종이에 기호가 나오거나 대기열이 멈춤 | 같은 문서를 추가로 보내기 전에 대기열과 종이 출력을 확인합니다. USB 연결과 전원을 확인한 뒤 해당 대기열에서 재개하세요. 재개 시 이미 인쇄된 부분이 다시 나올 수 있습니다. |
| 여백이 예상과 다름 | 페이지 크기와 배율을 확인합니다. 롤 폭 80 mm 중 인쇄 폭은 약 72 mm입니다. 절삭 여백은 페이지 아래쪽 이송 방향에 생깁니다. |

대기열 확인은 `lpstat -p -v`, 대기 작업 확인은 `lpstat -o`입니다. 상세 기록이 필요하면 `sudo cupsctl --debug-logging`을 실행하고 문제를 한 번 재현한 직후 `tail -n 100 /var/log/cups/error_log`를 확인합니다. 끝나면 `sudo cupsctl --no-debug-logging`으로 복원하세요. 공개 이슈에는 사용자 이름, 장치 식별자, 인쇄 문서명을 지운 오류 줄만 첨부하세요.

제거할 때는 작업이 끝난 뒤 **프린터 및 스캐너**에서 해당 대기열을 선택해 제거합니다. 설치 파일까지 제거하려면 Finder의 **이동 → 폴더로 이동…**에서 아래 두 파일을 각각 찾아 휴지통으로 옮깁니다. 관리자 인증이 필요할 수 있습니다.

- `/Library/Printers/SEWOOOpen/SLKTS100/rastertots100`
- `/Library/Printers/PPDs/Contents/Resources/SEWOO-SLK-TS100-Open.ppd`

## 개발과 라이선스

소스를 직접 빌드할 때는 Mac에 Xcode 명령줄 도구를 설치하고 저장소 폴더에서 `make`를 실행합니다. `python3 -m unittest discover -s tests -v`로 테스트하고 `sudo make install`로 설치할 수 있습니다. 범용 설치 파일은 `bash packaging/build.sh 1.0.0`으로 만듭니다. 테스트는 합성 원고로 획 사이 공백, 절삭, 다중 페이지, 복사 매수와 비정상 입력을 확인합니다.

MIT 라이선스입니다. SEWOO는 기기 제조사이며 이 저장소는 독립 구현입니다. [라이선스 전문](LICENSE)
