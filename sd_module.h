#pragma once
bool sdBegin();                       // opens next free LOGnnn.CSV, writes header
void sdWriteLine(const char *line);
void sdService();                     // call every loop(): periodic flush
bool sdIsOk();
