#   -------------------------------------------------------------
#   Salt — Deploy eggdrop park
#   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
#   Project:        Nasqueron
#   License:        Trivial work, not eligible to copyright
#   -------------------------------------------------------------

{% set bots = " ".join(pillar["viperserv_bots"].keys()) %}

#   -------------------------------------------------------------
#   Install service
#   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

{% if grains["os"] == "FreeBSD" %}
/usr/local/etc/rc.d/eggdrop:
  file.managed:
    - source: salt://roles/viperserv/eggdrop/files/rc/eggdrop
    - mode: 755
    - template: jinja
    - context:
        has_duid: {{ salt["node.has_duid"]() }}
{% endif %}

#   -------------------------------------------------------------
#   Configure service
#   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

{% if grains["os"] == "FreeBSD" %}

/etc/rc.conf.d/eggdrop:
  file.directory

/etc/rc.conf.d/eggdrop/instances:
  file.managed:
    - source: salt://roles/viperserv/eggdrop/files/rc/instances
    - template: jinja
    - context:
        bots: {{ bots }}

{% for botname, bot in pillar["viperserv_bots"].items() %}
/etc/rc.conf.d/eggdrop/{{ botname }}:
  file.managed:
    - source: salt://roles/viperserv/eggdrop/files/rc/per_instance
    - template: jinja
    - context:
        runas: {{ bot["runas"] | default("") }}
        botname: {{ botname }}
{% endfor %}

{% endif %}
