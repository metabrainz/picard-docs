.. MusicBrainz Picard Documentation Project

:index:`Submitting Cluster as a Release <cluster; submitting, release; submitting>`
===================================================================================

Picard can assist you in submitting information to the MusicBrainz database by populating the submission form on the website with data from your files after you review it on a page in your browser. This is typically used when you have the music files for an album, but it is not yet available on MusicBrainz.

Submitting multiple tracks as a cluster
----------------------------------------

To use this functionality, the steps to follow are:

Step 1
++++++++

Drag the batch of files to process from the browser pane to the "Unclustered Files" section in the clustering pane.

.. only:: not latex

   .. image:: images/submit_cluster_1.png
      :align: center

   |

.. only:: latex

   .. image:: images/submit_cluster_1.png
      :align: center
      :width: 75%

.. .. raw:: latex

..    \clearpage

Step 2
++++++++

Select the files in the clustering pane and combine them into album clusters using the :menuselection:`"Tools --> Cluster"` command. Picard will attempt to cluster the files based on their existing metadata. Depending on the quality of the metadata, you may need to manually add items to the cluster or remove items from the cluster to ensure that it is complete for the album, and does not contain any additional files.

.. only:: not latex

   .. image:: images/submit_cluster_2.png
      :align: center

   |

.. only:: latex

   .. image:: images/submit_cluster_2.png
      :align: center
      :width: 75%

.. .. raw:: latex

..    \clearpage

Step 3
+++++++

Once you have the proper files in the cluster and it is complete for the album, you can submit it to MusicBrainz by selecting the cluster and right-click to bring up the context menu. From there you should see an option to :menuselection:`"Submit cluster as release..."`.

.. only:: not latex

   .. image:: images/submit_cluster_3.png
      :align: center

   |

.. only:: latex

   .. image:: images/submit_cluster_3.png
      :align: center
      :width: 75%

.. .. raw:: latex

..    \clearpage

Step 4
+++++++

When the option is selected, Picard opens a review page in your browser showing a preview of the metadata to be seeded, followed by options to adjust it before sending it to MusicBrainz:

- :guilabel:`Split multiple artists` controls whether multi-artist credits are split into separate artists. Unchecking this drops individual ``MBID`` links.
- :guilabel:`Artist source tag` selects which tag to read artist names from:

  - :guilabel:`Auto` uses the plural list (``artists`` / ``albumartists``) when the singular tag has one credit and the plural tag has more than one entry. Otherwise, it falls back to the singular tag.
  - Plural (``artists`` / ``albumartists``) reads the plural list, falling back to the singular tag when the plural tag is empty.
  - Singular (``artist`` / ``albumartist``) reads the singular credit tag. Multi-valued tags are still split or joined based on the other options.

- :guilabel:`Join phrase mode` chooses between keeping join phrases from the artist credit or using :guilabel:`Custom join phrase` (used only when :guilabel:`Custom` is selected).
- :guilabel:`Date tag` selects which tag to read the release date from: :guilabel:`Auto` (reads ``releasedate``, falling back to ``date``), ``releasedate`` only, or ``date`` only.

Artists that will be linked by MusicBrainz ID are marked with an ``MBID`` badge linking to the artist page on MusicBrainz, which you can open to verify that the artist has been matched correctly before submitting.

With JavaScript enabled, most option changes refresh the preview automatically. While an edit is pending (such as switching to :guilabel:`Custom`), the submit button stays disabled until the preview is updated. You can select :guilabel:`Update preview` to refresh the preview after you have made changes, or :guilabel:`Reset defaults` to reset the preview and your remembered options back to the defaults. Picard remembers your last-used options separately for releases and standalone recordings whenever you update the preview. When you are ready, select :guilabel:`Open release editor on MusicBrainz`.

.. only:: not latex

   .. image:: images/submit_cluster_review.png
      :align: center
      :alt: Seeding review page showing the preview and seeding options

   |

.. only:: latex

   .. image:: images/submit_cluster_review.png
      :align: center
      :width: 100%
      :alt: Seeding review page showing the preview and seeding options

Step 5
+++++++

MusicBrainz will then present a confirmation screen in your browser. You can see the information that will be submitted by expanding the "Data submitted with this request" link.

.. only:: not latex

   .. image:: images/submit_cluster_4.png
      :align: center

   |

.. only:: latex

   .. image:: images/submit_cluster_4.png
      :align: center
      :width: 100%

Step 6
+++++++

Selecting :guilabel:`Continue` will open an "Add Release" edit screen with the fields populated with your information. From here you can check and submit your edit as if you had entered all of the information manually.

.. note::

   Before submitting the edit, you should check that all of the information has been correctly entered in accordance with the `MusicBrainz Style Guides <https://musicbrainz.org/doc/Style>`_ and that the artist and release groups have been matched to existing items as appropriate. You should also add an edit note citing the source of the information.


Submitting a single track
--------------------------

You can also use this feature to submit a single track as a release or as a standalone recording. To do this, right-click the file and select either :menuselection:`"Submit file as standalone recording..."` or :menuselection:`"Submit file as release..."` as appropriate. Picard opens the same review page in your browser before sending the data to MusicBrainz. For standalone recordings, the :guilabel:`Date tag` option is omitted, the submit button reads :guilabel:`Open recording editor on MusicBrainz`, and options are remembered separately from releases.

.. note::

   Be sure to confirm the information has been correctly entered in accordance with the `MusicBrainz Style Guides <https://musicbrainz.org/doc/Style>`_ and that the artist and release groups have been matched to existing items as appropriate. You should also add an edit note citing the source of the information.

.. raw:: latex

   \clearpage
