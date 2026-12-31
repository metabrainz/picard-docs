.. MusicBrainz Picard Documentation Project

Built-in Columns
================

Picard's Cluster pane and Album pane can show a number of built-in columns with information about your files, albums and tracks. The columns available for each of the panes are listed below. If you need to show something that is not listed here, you can create your own :doc:`custom columns <custom_columns>`.


Showing and Hiding Columns
--------------------------

To show or hide a column, right-click any column header in the Cluster pane or Album pane and check or uncheck the column name. The columns are grouped in the menu by the type of item they display.

.. only:: not latex

   .. image:: images/builtin_columns.png
      :align: center

   |

.. only:: latex

   .. image:: images/builtin_columns.png
      :width: 75%
      :align: center


By default, the Title, Length and Artist columns are shown in both panes, and the Match column is also shown in the Album pane. The Title column is always shown.

A column can be empty if there is no information available for an item.

..  note::

   The columns available in the Cluster pane and Album pane are not the same. Some columns are only available in one of the panes. The tables below list the columns available in one or both panes.

Album Items
-----------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Column
     - Description
   * - Album Artist
     - The artists primarily credited on the release.
   * - Album
     - The title of the release.
   * - Disc Subtitle
     - The title of the individual disc in the release, if it has one.
   * - Disc No.
     - The number of the disc in the release that contains the track.
   * - Catalog No.
     - The numbers assigned to the release by its labels.
   * - Barcode
     - The barcode assigned to the release.
   * - Media
     - The type of medium on which the release was distributed, such as CD.
   * - Date
     - The date that the release was issued. This may be a partial date, such as only the year.
   * - Original Release Date
     - The original release date. By default this is the date of the earliest release in the release group.
   * - Release Date
     - The ``releasedate`` tag. This is not filled by default, but can be set by scripts or plugins.

Track Items
-----------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Column
     - Description
   * - Length
     - The playing time.
   * - Artist
     - The artists credited on the track.
   * - Composer
     - The composers of the music. This requires track relationships to be enabled in the metadata options.
   * - Track No.
     - The number of the track on the disc.
   * - Genre
     - The genres in the ``genre`` tag. Genres from MusicBrainz are only added if enabled in the genre options.
   * - ISRC
     - The International Standard Recording Code, which identifies a recording.
   * - ISWC
     - The International Standard Musical Work Code, which identifies a musical work.

File Items
----------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Column
     - Description
   * - Size
     - The size of the file.
   * - File Type
     - The audio format of the file.
   * - Bitrate
     - The approximate bitrate of the file in kbps.
   * - Directory
     - The folder that contains the file.
   * - File Name
     - The name of the file without its extension.
   * - File Extension
     - The extension of the file.
   * - File Creation Time
     - The file creation time as reported by the file system.

Image Items
-----------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Column
     - Description
   * - Cover
     - The number of cover art images.
   * - Cover Dimensions
     - The dimensions of the front cover image.

Miscellaneous
-------------

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Column
     - Description
   * - Fingerprint status
     - An icon showing whether an AcoustID fingerprint has been calculated for the file and, if so, whether it has already been submitted. Hover over the icon for details. The header of this column shows a fingerprint icon instead of the column name.
   * - Match
     - An icon showing how many of the tracks on the album have files matched to them. Hover over the icon for a tooltip with the match percentage and counts of missing tracks, duplicate files, extra files, and unmatched files. Shown only in the Album pane.
   * - Modified
     - Shows "Yes" if the album has files with unsaved changes, otherwise "No". Shown only in the Album pane. (*since Picard 3.1*)
   * - Complete
     - Shows "Yes" if every track on the album has one matched file and the album has no unmatched files, otherwise "No". Shown only in the Album pane. (*since Picard 3.1*)
