.. MusicBrainz Picard Documentation Project

:index:`Tag Options <configuration; tag options>`
=================================================

.. only:: not latex

   .. image:: images/options-tags.png
      :align: center

.. only:: latex

   .. image:: images/options-tags.png
      :width: 70%
      :align: center

.. _opt_tags_write_tags_to_files:

**Write tags to files**

   Uncheck to disable Picard from writing metadata to your files. Picard may still move or rename your files according to your settings.

.. _opt_tags_preserve_timestamps_of_tagged_files:

**Preserve timestamps of tagged files**

   If checked, Picard will not update the "Last Modified" date and time of your music files when it writes new tags to them.

.. _opt_tags_clear_existing_tags:

**Clear existing tags**

   Checking this will remove all existing metadata and leave your files with only MusicBrainz metadata. Information you may have added through another media player such as "genre", "comments" or "ratings" will be removed. To keep ratings, see "Preserve these tags from being cleared or overwritten with MusicBrainz data" below.

.. _opt_tags_keep_embedded_images_when_clearing_tags:

**Keep embedded images when clearing tags**

   The default is for Picard to remove any embedded images from the files when clearing existing tags. Checking this option will keep the embedded images in the files.

.. _opt_tags_remove_id3_tags_from_flac_files:

**Remove ID3 tags from FLAC files**

   Check to remove ID3 tags from FLAC files - Vorbis Comments are recommended for FLAC files. Picard will write Vorbis Comments to FLAC files regardless of this setting.

.. _opt_tags_remove_apev2_tags_from_mp3_files:

**Remove APEv2 tags from MP3 files**

   Check to remove APEv2 tags from MP3 files - ID3 is recommended for MP3 files. Picard will write ID3 tags to MP3 files regardless of this setting.

.. _opt_tags_fix_missing_seekpoints_for_flac_files:

**Fix missing seekpoints for FLAC files**

   Some software has issues handling FLAC files that have an empty seek table metadata block. When this option is enabled empty and hence unused seek table blocks will be removed from the files on saving.

.. _opt_tags_preserve_these_tags_from_being_cleared:

**Preserve these tags from being cleared or overwritten with MusicBrainz data**

   This is an advanced option: If you have tags which you need to preserve, enter their names here to stop Picard from overwriting them.

   To preserve ratings, enter one of the following:

   * ``rating`` keeps all ratings in the file.
   * ``rating:user@example.com`` keeps only that user's rating (Vorbis and ID3 tags only).

   Ratings from MusicBrainz won't replace a preserved rating, even if "Clear existing tags" is disabled.

.. _opt_tags_do_not_sanitize_dates_for_these:

**Do not sanitize dates for these tag formats**

   Normally Picard will sanitize the dates stored in tags. This option allows you to override that sanitization for the selected formats.

.. only:: html and not epub

   .. seealso::

      Details:
      :doc:`options_tags_compatibility_id3` /
      :doc:`options_tags_compatibility_aac` /
      :doc:`options_tags_compatibility_ac3` /
      :doc:`options_tags_compatibility_wave`

.. toctree::
   :hidden:

   options_tags_compatibility_id3
   options_tags_compatibility_aac
   options_tags_compatibility_ac3
   options_tags_compatibility_wave
