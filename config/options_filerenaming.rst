.. MusicBrainz Picard Documentation Project

.. _opt_file_naming:

:index:`File Naming Options <pair: configuration; file naming>`
===============================================================

These options determine how Picard handles files when they are saved with updated metadata.

.. only:: not latex

   .. image:: images/options-filenaming.png
      :align: center

.. only:: latex

   .. image:: images/options-filenaming.png
      :width: 80%
      :align: center

.. _opt_filerenaming_move_files_when_saving:

**Move files when saving**

   If selected, this option tells Picard to move your audio files to a new directory when it saves them. One use for this is to keep your work organized: all untagged files are under "Directory A", and when Picard tags them it moves them to "Directory B". When "Directory A" is empty, your tagging work is done.

   If this option is left unchecked, then Picard will leave the files in the same directory when they are saved.

   .. note::

      The "Rename Files" and "Move Files" options are independent of one another. "Rename Files" refers to Picard changing file names, typically based on artist and track names. "Move Files" refers to Picard moving files to new directories, based on a specified parent directory and subdirectories, typically based on album artist name and release title. However, they both use the same "file naming string". "Move files" uses the portion up until the last '/'. "Rename files" uses the portion after the last '/'.

.. _opt_filerenaming_destination_directory:

**Destination directory**

   This specifies the destination parent directory to which files are moved when they are saved, if the "Move files when saving" option is selected. If you use the directory "." the files will be moved relative to their current location. If they are already in some sort of directory structure, this will probably not do what you want!

.. _opt_filerenaming_move_additional_files:

**Move additional files**

   Enter patterns that match any other files you want Picard to move when saving music files (e.g.: "Folder.jpg", "\*.png", "\*.cue", "\*.log"). Patterns support the Unix shell-style wildcards, and are separated by spaces. The wildcard patterns available are:

   =========== ===================================
   **Pattern** **Meaning**
   =========== ===================================
   \*          matches everything
   ?           matches any single character
   \[seq\]     matches any character in *seq*
   \[!seq\]    matches any character not in *seq*
   =========== ===================================

   For a literal match, wrap the meta-characters in brackets. For example, '\[?\]' matches the character '?'.

   When these additional files are moved they will end up in the release directory with your music files. In a pattern, the '\*' character matches zero or more characters. Other text, like ".jpg", matches those exact characters. Thus "\*.jpg" matches "cover.jpg", "liner.jpg", "a.jpg", and ".jpg", but not "nomatch.jpg2".

   .. note::

      This option can also be used to move subdirectories to the new release directory. This is done by specifying the name of the subdirectory in the list of files to be moved. For example, if your album folders have a subfolder called "Artwork", "covers" or "scans" that contains additional image files that you also want to move to the new release directory, simply add "artwork", "covers" and "scans" to the list of additional file matching patterns.

.. _opt_filerenaming_delete_empty_directories:

**Delete empty directories**

   When selected, Picard will remove directories that have become empty once a move is completed. Leave this unchecked if you want Picard to leave the source directory structure unchanged. Checking this box may be convenient if you are using the "move files" option to organize your work. An empty directory has no more work for you to do, and deleting the directory makes that clear.

.. _opt_filerenaming_overwrite_existing_files:

**Overwrite existing files**

   Unless selected, if a file is found at the destination, the operation for that specific additional file is skipped, and the original file is left untouched. This ensures that no data is unintentionally overwritten.

.. _opt_filerenaming_rename_files_when_saving:

**Rename files when saving**

   Select this option to let Picard change the file and directory names of your files when it saves them, in order to make the file and directory names consistent with the new metadata.

.. _opt_filerenaming_companion_file_extensions:

**Rename and move files with these extensions together with the audio file**

   As of Picard version 3.1, files that belong to a single audio file, such as lyrics, can be renamed and moved together with it. Enter the extensions of these files, separated by spaces. The default is ".lrc". Clear the field to turn this off. The option is available if at least one of "Rename files when saving" and "Move files when saving" is selected.

   A file is only handled if it is in the same directory as the audio file and has the same name, with the extension either replaced or added. For example, when "track03.mp3" is saved as "01 - Bohemian Rhapsody.mp3", then "track03.lrc" becomes "01 - Bohemian Rhapsody.lrc" and "track03.mp3.lrc" becomes "01 - Bohemian Rhapsody.mp3.lrc". Files that belong to the whole release, such as "cover.jpg", are not affected. Wildcards and the extensions of supported audio formats cannot be used. On case-sensitive file systems ".lrc" does not match "track03.LRC", so add both ".lrc" and ".LRC" if needed.

   If a file with the new name already exists, it is only replaced if "Overwrite existing files" is selected. Otherwise the existing file is kept, and the other one stays in the source directory under its old name.

   .. note::

      This option takes precedence over :ref:`"Move additional files" <opt_filerenaming_move_additional_files>`. If the patterns there include "\*.lrc", lyrics with the same name as the audio file are renamed with it instead of being moved under their old name. Lyrics of other files loaded in Picard stay in place until those files are saved. Any other files matching "\*.lrc" are still moved without being renamed.

.. _opt_filerenaming_active_file_naming_script:

**Active file naming script**

   As of Picard version 2.7, multiple file naming scripts are supported. This option allows the user to select the file naming script to use from the list of scripts available. Scripts can be either system preset scripts or user-defined scripts. The available scripts are managed in the :doc:`File naming script editor <options_filerenaming_editor>` screen, which is available from the :menuselection:`"Options --> File naming scripts --> Edit scripts…"` menu item.

.. _opt_filerenaming_files_will_be_named_like_this:

**Files will be named like this**

   Below the file naming script selector is a section showing examples of the output of the script in two columns: Before and After. If you select files from the Cluster pane or Album pane prior to opening the Options screen, up to 10 files will be randomly chosen from your selection as file naming examples. If you have not selected any files, then some default examples will be provided.

.. note::

   Any new tags set or tags modified by the file naming script will not be written to the output files' metadata.

.. only:: html and not epub

   .. seealso::

      :doc:`options_filerenaming_editor` /
      :doc:`options_filerenaming_compat`

.. toctree::
   :hidden:

   options_filerenaming_editor
   options_filerenaming_compat
