#pragma once
void usbBegin();
void usbSetStatus(const char *s);     // boot status text, printed on every PC connect
void usbWriteLine(const char *line);  // sends status + header automatically on (re)connect
