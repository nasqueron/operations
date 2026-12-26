#   -------------------------------------------------------------
#   Salt — Provision gear.dereckson.be website
#   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
#   Project:        DcK Area
#   License:        Trivial work, not eligible to copyright
#   -------------------------------------------------------------

/var/wwwroot/dereckson.be/gear:
  git.cloned:
    - name: https://github.com/dereckson/gear
    - target: /var/wwwroot/dereckson.be/gear
    - user: deploy
