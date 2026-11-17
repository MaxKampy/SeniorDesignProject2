#pragma once
bool radioBegin();
void radioSend(const char *line);  // rate-limited + non-blocking; safe to call every loop
bool radioIsOk();
