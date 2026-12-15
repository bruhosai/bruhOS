"""Color-blob bearing must aim at the blob, not its bounding-rect centre.

Failing-test-first for a reproduced defect: on base, ``ColorBlobDetector``
aimed ``bearing_deg`` at ``x + w / 2`` from ``cv2.boundingRect``. For an
occluded / L-shaped blob that point can lie in the empty notch beside the
object (4.1 degrees off in the scratch reproduction, against an 8-degree
aim tolerance in ``look_at``), so the robot faces empty space next to the
block it was told to face. The area centroid of the contour polygon is
where the blob's pixels actually are.
"""

from bruhos.body.perception import _contour_centroid


def test_l_shaped_blob_centroid_is_on_the_blob_not_the_bbox_centre():
    # Top bar 300x100 plus left leg 100x200; bbox centre is (450, 150),
    # which is in the empty notch. Area centroid is (410, 110).
    contour = [[(300, 0)], [(600, 0)], [(600, 100)], [(400, 100)], [(400, 300)], [(300, 300)]]
    assert _contour_centroid(contour, (450.0, 150.0)) == (410.0, 110.0)


def test_rectangular_blob_centroid_matches_its_centre():
    contour = [[(10, 20)], [(30, 20)], [(30, 50)], [(10, 50)]]
    assert _contour_centroid(contour, (0.0, 0.0)) == (20.0, 35.0)


def test_degenerate_contour_falls_back():
    assert _contour_centroid([[(5, 5)], [(5, 5)]], (1.0, 2.0)) == (1.0, 2.0)
    assert _contour_centroid([], (1.0, 2.0)) == (1.0, 2.0)
