"""Wspólne dla testów skryptu Auchan: testy logiki zakupów widzą wszystkie zakładki i akcje panelu naraz.
Samo przełączanie, zwijanie i chowanie sprawdza na prawdziwym panelu uklad_panelu.py."""
def odkryj(js):
  o="[hidden]{display:none!important}";assert js.count(o)==1,'zmienił się styl panelu';return js.replace(o,".pane[hidden],.ac[hidden]{display:flex!important}.pane[hidden]{display:block!important}")
