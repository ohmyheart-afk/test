"""올리기 전후 양쪽에서 돌도록, 버전 따라 위치가 바뀐 import만 모아 둔다.

(wagtail.core → wagtail, Query의 이동 등.) 앱 코드는 여기서 import하지 않는다.
"""

try:  # Wagtail 3+ (core 이름 제거 후)
    from wagtail.models import Collection, Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Collection, Page, Site

try:  # Wagtail 5+ : search_promotions 로 이동
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # Wagtail 2.x
    from wagtail.search.models import Query

from wagtail.images import get_image_model

Image = get_image_model()
