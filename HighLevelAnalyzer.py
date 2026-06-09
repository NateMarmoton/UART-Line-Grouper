# High Level Analyzer
# For more information and documentation, please go to https://support.saleae.com/extensions/high-level-analyzer-extensions

from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame, ChoicesSetting


class Hla(HighLevelAnalyzer):
    line_ending = ChoicesSetting(choices=('LF', 'CRLF', 'CR', 'Any CR/LF'))

    result_types = {
        'line': {
            'format': '{{data.text}}'
        }
    }

    def __init__(self):
        self._buffer = []
        self._line_start_time = None
        self._pending_cr = False
        self._pending_cr_start = None
        self._skip_lf_after_cr = False

    def _append_char(self, ch: str, start_time):
        if self._line_start_time is None:
            self._line_start_time = start_time
        self._buffer.append(ch)

    def _emit_line(self, end_time, fallback_start_time):
        start_time = self._line_start_time if self._line_start_time is not None else fallback_start_time
        text = ''.join(self._buffer)

        self._buffer = []
        self._line_start_time = None

        return AnalyzerFrame('line', start_time, end_time, {'text': text, 'length': len(text)})

    @staticmethod
    def _extract_byte(frame: AnalyzerFrame):
        value = frame.data.get('data')
        if isinstance(value, int):
            return value & 0xFF
        if isinstance(value, (bytes, bytearray)) and len(value) > 0:
            return value[0]
        return None

    def decode(self, frame: AnalyzerFrame):
        if frame.type != 'data':
            return None

        data_byte = self._extract_byte(frame)
        if data_byte is None:
            return None

        ch = chr(data_byte)

        if self.line_ending == 'CRLF':
            if self._pending_cr:
                if ch == '\n':
                    self._pending_cr = False
                    self._pending_cr_start = None
                    return self._emit_line(frame.end_time, frame.start_time)

                self._append_char('\r', self._pending_cr_start)
                self._pending_cr = False
                self._pending_cr_start = None

            if ch == '\r':
                self._pending_cr = True
                self._pending_cr_start = frame.start_time
                return None
            if ch == '\n':
                return self._emit_line(frame.end_time, frame.start_time)

            self._append_char(ch, frame.start_time)
            return None

        if self.line_ending == 'LF':
            if ch == '\n':
                return self._emit_line(frame.end_time, frame.start_time)
            self._append_char(ch, frame.start_time)
            return None

        if self.line_ending == 'CR':
            if ch == '\r':
                return self._emit_line(frame.end_time, frame.start_time)
            self._append_char(ch, frame.start_time)
            return None

        if self._skip_lf_after_cr and ch == '\n':
            self._skip_lf_after_cr = False
            return None

        self._skip_lf_after_cr = False

        if ch == '\r':
            self._skip_lf_after_cr = True
            return self._emit_line(frame.end_time, frame.start_time)
        if ch == '\n':
            return self._emit_line(frame.end_time, frame.start_time)

        self._append_char(ch, frame.start_time)
        return None
