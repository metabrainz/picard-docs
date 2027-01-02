.. MusicBrainz Picard Documentation Project

:index:`Quick Settings Menu <configuration; quick settings menu>`
=================================================================

Picard version 3 introduced a new :menuselection:`"Options --> Quick settings"` menu to allow quick toggling of selected option settings without having to open the main :menuselection:`"Options --> Options..."` window.

.. only:: not latex

   .. image:: images/options-interface-quick-menu-example.png
      :align: center

   |

.. only:: latex

   .. image:: images/options-interface-quick-menu-example.png
      :width: 100%
      :align: center

The user can select which options settings appear in this :menuselection:`"Quick settings"` menu in the "Quick Settings Menu" section of the :menuselection:`"Options --> Options..."` window.

.. only:: not latex

   .. image:: images/options-interface-quick-menu.png
      :align: center

.. only:: latex

   .. image:: images/options-interface-quick-menu.png
      :width: 75%
      :align: center

All selected option settings will appear in the :menuselection:`"Quick settings"` menu, and if there are no option settings selected the :menuselection:`"Quick settings"` menu will only include the link to options page where the quick settings menu items are selected.

Options From Plugins
--------------------

.. only:: not latex

   .. image:: images/options-interface-quick-menu-plugin-options.png
      :align: center
      :alt: Quick Settings Menu options page with the Plugins section expanded, showing plugin boolean options that can be selected

   |

.. only:: latex

   .. image:: images/options-interface-quick-menu-plugin-options.png
      :width: 75%
      :align: center
      :alt: Quick Settings Menu options page with the Plugins section expanded, showing plugin boolean options that can be selected

Boolean options from an enabled plugin that has its own options page can also be selected in the "Quick Settings Menu" section of the :menuselection:`"Options --> Options..."` window and toggled from the :menuselection:`"Quick settings"` menu. Non-boolean plugin options do not appear and therefore cannot be selected for inclusion in the :menuselection:`"Quick settings"` menu. If a plugin option has no title, its internal name is shown instead, such as ``enable_live`` or ``enable_remix`` in the image above.

.. only:: not latex

   .. image:: images/options-interface-quick-menu-plugin-tooltip.png
      :align: center
      :alt: Quick settings menu with the plugin option Calculate album gain/peak checked and a tooltip naming the plugin ReplayGain 2.0

   |

.. only:: latex

   .. image:: images/options-interface-quick-menu-plugin-tooltip.png
      :width: 100%
      :align: center
      :alt: Quick settings menu with the plugin option Calculate album gain/peak checked and a tooltip naming the plugin ReplayGain 2.0

If a plugin option title is unique in the menu, that title is shown as-is. If the title clashes with another item, the plugin option is shown as ``Option (Plugin)``. Every plugin row has a tooltip naming the plugin.

If the plugin is disabled or removed, those toggles are hidden from the :menuselection:`"Quick settings"` menu until the plugin is reinstalled or enabled again. The selection in the "Quick Settings Menu" section of the :menuselection:`"Options --> Options..."` window is kept, so the option is shown again when the plugin is reinstalled or enabled. :guilabel:`Restore Defaults` clears hidden selections.
