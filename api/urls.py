from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *
# from .views import RequestDeleteImageView

# auction_product_delete_image = AuctionProductViewSet.as_view({
#     'delete': 'delete_image'
# })
router = DefaultRouter()

router.register(r'addresses', AddressViewSet, basename='address')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'subcategories', SubCategoryViewSet, basename='subcategory')
router.register(r'brands', BrandViewSet, basename='brand')
router.register(r'sizes', SizeViewSet, basename='size')
router.register(r'colors', ColorViewSet, basename='color')
router.register(r'dimensions', DimensionViewSet, basename='dimension')
router.register(r'product-images', ProductImageViewSet, basename='product-image')
router.register(r'cart', CartViewSet, basename='cart')
router.register(r'cart-items', CartItemViewSet, basename='cart-item')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'order-items', OrderItemViewSet, basename='order-item')
router.register(r'policies', PolicyViewSet, basename='policy')
router.register(r'blogs', BlogViewSet, basename='blog')
router.register(r'hero-slides', HeroSlideViewSet, basename='hero-slide')

urlpatterns = [
    path('', include(router.urls)),
    # googlelogin
    # User Profile Register and Detail View
    path('register/', UserProfileRegisterViewSet.as_view(), name='user-profile-register'),
    path('profile/', UserProfileDetailView.as_view(), name='user-profile-detail'),
    # # Product View
    path('products/', ProductViewSet.as_view(), name='product-list'),
    path('products/details-by-id/', ProductDetailViewByID.as_view(), name='product-detail-by-id'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    # Vendor Profile Register and Detail View
    # path('seller/', SellerRegisterView.as_view(), name='seller-register'),
    path('seller/send-otp/', SendOTPView.as_view(), name='send-otp'),
    path('seller/verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('seller/registration/', SellerRegisterView.as_view(), name='seller-registration'),
    path('seller/login/', SellerLoginView.as_view(), name='seller-login'),
    path('seller/order/', SellerOrderViewSet.as_view(), name='seller-order'),
    path('seller/dashboard/', SellerDashboardAPIView.as_view(), name='seller-dashboard'),
    path('seller/order/<int:pk>/', SellerOrderViewSet.as_view(), name='seller-order-detail'),
    path('seller/profile/details/', SellerPersonalInfoViewSet.as_view({'get': 'retrieve', 'put': 'update'})),
    path('seller/profile/store/', SellerStoreDetailViewSet.as_view({'get': 'retrieve', 'put': 'update'})),
    ## SELLER BANK DETAILS ##
    path('seller/profile/bank/', SellerBankDetailViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy', 'post': 'create'})),
    path('seller/payouts/', SellerPayoutAPIView.as_view(), name='seller-payouts'),
    path('seller/analytics/', SellerAnalyticsAPIView.as_view(), name='seller-analytics'),
    path('seller-account/request-delete/', SellerDeleteRequestView.as_view(), name='seller-request-delete'),
    path("seller-delete-image/<int:image_id>/", RequestDeleteImageView.as_view(), name="request-delete-image"),
    path('seller/change-password/', SellerChangePasswordView.as_view(), name='seller-change-password'),
    #Seller delivery apis
    path("seller/shipment/create/", CreateShipmentAPIView.as_view(), name="create-shipment"),
    path("seller/shipment/track/", SellerTrackingAPIView.as_view(), name="track-shipment"),
    path("seller/shipment/cancel/", CancelShipmentAPIView.as_view(), name="cancel-shipment"),
    path("seller/shipment/pickup/", PickupRequestAPIView.as_view(), name="pickup-request"),
    #Seller order management apis
    path("orders", OrderListAPIView.as_view(), name="order-list"),
    path("orders/<int:id>", OrderDetailAPIView.as_view(), name="order-detail"),
    path("orders/<int:id>/status", OrderStatusUpdateAPIView.as_view(), name="order-status-update"),
    path("orders/download", OrderDownloadAPIView.as_view(), name="order-download"),
    path("orders/labels", OrderLabelsAPIView.as_view(), name="order-labels"),
    #Return/Rto management apis
    path("returns/", ReturnListAPIView.as_view(), name="return-list"),
    path("returns/<int:pk>/", ReturnDetailAPIView.as_view(), name="return-detail"),
    path("returns/tracking/", ReturnTrackingAPIView.as_view(), name="return-tracking"),
    path("courier-partners/", CourierPartnerListAPIView.as_view(), name="courier-partners"),
    path("courier-partners/select/", CourierPartnerSelectAPIView.as_view(), name="select-courier-partner"),
    #pricing api 
    path("pricing-overview/", PricingOverviewAPIView.as_view(), name="pricing-overview"),
    path("pricing-products/", PricingProductListAPIView.as_view(), name="pricing-products"),
    path("update-products_price/<int:pk>/", UpdateProductPriceAPIView.as_view(), name="update-product-price"),
    path("bulk-price-update/", BulkPriceUpdateAPIView.as_view(), name="bulk-price-update"),
    #claim apis
    path("claims/", ClaimListAPIView.as_view(), name="claim-list"),
    path("claims/create/", ClaimCreateAPIView.as_view(), name="claim-create"),
    path("claims/<int:pk>/", ClaimDetailAPIView.as_view(), name="claim-detail"),
    path("claims/raise/", RaiseClaimAPIView.as_view(), name="claim-raise"),
    path("claims/recent-features/", ClaimFeaturesAPIView.as_view(), name="claim-features"),
    #inventory apis
    path("inventory/", InventoryListView.as_view(), name="inventory-list"),
    path("inventory/<int:pk>/", InventoryUpdateView.as_view(), name="inventory-update"),
    path("inventory/bulk-update/", BulkInventoryUpdateView.as_view(), name="inventory-bulk-update"),
    path("inventory/catalogs/", InventoryCatalogsView.as_view(), name="inventory-catalogs"),
    path("inventory/bulk-stock-update/", BulkStockUpdateView.as_view(), name="inventory-bulk-stock-update"),
    path("inventory/low-stock/", LowStockView.as_view(), name="inventory-low-stock"),
    # Barcode apis
    path("packaging/barcoded/overview", BarcodedPackagingOverview.as_view(), name="barcoded-packaging-overview"),
    path("packaging/barcoded/buy", BuyBarcodedPackaging.as_view(), name="barcoded-packaging-buy"),
    path("packaging/barcoded/scan", ScanBarcodedPackaging.as_view(), name="barcoded-packaging-scan"),
    path("packaging/barcoded/stats", BarcodedPackagingStats.as_view(), name="barcoded-packaging-stats"),
    #image bulk upload
    path("images/bulk-upload", BulkUploadView.as_view(), name="bulk-image-upload"),
    path("images/bulk-upload/status", BulkUploadStatusView.as_view(), name="bulk-image-upload-status"),
    path("images/upload-rules", ImageUploadRulesView.as_view(), name="image-upload-rules"),
    path('bulk-image-uploads/', BulkImageUploadListAPIView.as_view(), name='bulk-image-upload-list'),

    #Product Quality Management APIs
    path("quality/overview", QualityOverviewAPIView.as_view()),
    path("quality/score", QualityScoreView.as_view()),
    path("quality/top-feedback", QualityTopFeedbackView.as_view()),
    path("quality/recommendations", QualityRecommendationsAPIView.as_view()),
    path("quality/fix-issue", FixQualityIssueView.as_view()),
    path("quality/blocked-products", BlockedProductsView.as_view()),
    # path('seller/product-details-dashboard/', SellerProductDetailsDashboardAPIView.as_view(), name='seller-product-details-dashboard'),
    #favorite product 
    # path('favourites/product/<int:pk>/', RemoveFromFavouriteProductAPIView.as_view(), name='remove-from-favourite-product'),
    # path('favourites/product/', FavouriteProductAPIView.as_view(), name='favourite-product'),
    path('seller/products/', SellerProductViewSet.as_view({'get': 'list', 'post': 'create'}), name='seller-product-list'),
    path('seller/products/<int:pk>/', SellerProductViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='seller-product-detail'),
    path('auction-products/', AuctionProductViewSet.as_view({'get': 'list', 'post': 'create'}), name='auction-product-list'),
    path('auction-products/<int:pk>/', AuctionProductViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='auction-product-detail'),
    # path('auction-products/<int:pk>/delete-image/<int:image_id>/', auction_product_delete_image, name='auction-product-delete-image'),
    path('auctions/ending-soon/', EndingSoonAuctionProductListView.as_view(), name='ending-soon-auctions'),
    ## IMAGE DELETE BY THE ID ####

    path('favourites/product/', AddToFavouriteProductAPIView.as_view(), name='add-to-favourite-product'),
    # Reel View
    path('reels-video/upload/', ReelsVideoUploadView.as_view(), name='reels-video-upload'),
    # update password
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    #show all reels to user
    path('reels/', ReelsVideoList.as_view(), name='reels-list'),
    # check pincode Serviceavalability
    path('check-pincode/', PincodeServiceabilityAPIView.as_view(), name='check-pincode'),
    #draft apis
    path("drafts/", ProductDraftListAPIView.as_view(), name="draft-list"),
    path("drafts/create/", ProductDraftCreateAPIView.as_view(), name="draft-create"),
    path("drafts/<int:pk>/update/", ProductDraftUpdateAPIView.as_view(), name="draft-update"),
    path("drafts/<int:pk>/publish/", ProductPublishAPIView.as_view(), name="draft-publish"),
    path("drafts/<int:pk>/delete/", ProductDraftDeleteAPIView.as_view(), name="draft-delete"),
    #aution draft apis
    path('auction-drafts/', AuctionDraftListAPIView.as_view(), name='auction-draft-list'),
    path('auction-drafts/create/', AuctionDraftCreateAPIView.as_view(), name='auction-draft-create'),
    path('auction-drafts/<int:pk>/', AuctionDraftDetailAPIView.as_view(), name='auction-draft-detail'),
    #catalog bulk/ single upload
    path('single-catalog/', SingleCatalogUploadView.as_view(), name='single-catalog-upload'),
    path('bulk-catalog/', BulkCatalogUploadView.as_view(), name='bulk-catalog-upload'),
    path('catalog-uploads/status/', CatalogUploadStatusView.as_view(), name="catalog-upload-status"),
    path('catalog-uploads/qc-status', CatalogUploadQCStatusView.as_view(), name="catalog-upload-qc-status"),
    #warehouse apis
    path("warehouse/join/", WarehouseJoinListCreateAPIView.as_view(), name="warehouse-join-list-create"),
    path("warehouse/join/<int:pk>/", WarehouseJoinDetailAPIView.as_view(), name="warehouse-join-detail"),
    path("warehouse/request-callback/", WarehouseRequestCallbackAPIView.as_view(), name="warehouse-request-callback"),
    path("warehouse/benefits/", WarehouseBenefitsAPIView.as_view(), name="warehouse-benefits"),
    path("warehouse/status/", WarehouseStatusAPIView.as_view(), name="warehouse-status"),
    #influencer apis
    path("influencer-marketing/overview", InfluencerOverviewView.as_view(), name="influencer-overview"),
    path("influencer-marketing/opt-in", InfluencerOptInView.as_view(), name="influencer-opt-in"),
    path("influencer-marketing/opt-out", InfluencerOptOutView.as_view(), name="influencer-opt-out"),
    path("influencer-marketing/visibility", InfluencerVisibilityView.as_view(), name="influencer-visibility"),
    #Advertisement  apis
    path("ads/overview", AdsOverview.as_view(), name="ads-overview"),
    path("ads/create-campaign", CreateCampaign.as_view(), name="create-campaign"),
    path("ads/campaigns", ListCampaigns.as_view(), name="list-campaigns"),
    path("ads/campaign/<int:id>", CampaignDetail.as_view(), name="campaign-detail"),
    path("ads/performance", CampaignPerformance.as_view(), name="ads-performance"),
    #Promotions  apis
    path("promotions/events/upcoming", UpcomingEventsView.as_view(), name="upcoming-events"),
    path("promotions/events/live", LiveEventsView.as_view(), name="live-events"),
    path("promotions/events/expired", ExpiredEventsView.as_view(), name="expired-events"),
    path("promotions/events/participate", ParticipateEventView.as_view(), name="participate-event"),
    path("promotions/flexi-growth-offers", FlexiGrowthOffersView.as_view(), name="flexi-growth-offers"),
    path("promotions/daily-deals", DailyDealsView.as_view(), name="daily-deals"),
    path("promotions/flash-events", FlashEventsView.as_view(), name="flash-events"),
   #Instant Cash Management APIs 
    path("instant-cash/express-interest", ExpressInterestView.as_view()),
    path("express-interest/<int:pk>/", ExpressInterestDeleteView.as_view(), name="express-interest-delete"),
    path("instant-cash/status", LoanStatusView.as_view()),
    path("instant-cash/terms", LoanTermsView.as_view()),
    path("instant-cash/<int:pk>/approve", ApproveLoanView.as_view()),
    path("instant-cash/<int:pk>/reject", RejectLoanView.as_view()),
    #order tracking api for customer
    path('tracking/timeline/', OrderTrackingTimelineAPIView.as_view(), name='tracking-timeline'),
    path("products/stock-status/", StockStatusAPIView.as_view(), name="stock-status"),
    #create warehouse
    path('create-warehouse/', CreateWarehouseView.as_view(), name='create-warehouse'),
    #Q& A apis
    path('questions/ask/', AskQuestionAPIView.as_view(), name='ask-question'),
    path('questions/answer/', AnswerQuestionAPIView.as_view(), name='answer-question'),
    path('notifications/', NotificationListView.as_view(), name='notification-list'),
    path('notifications/<int:pk>/mark-read/', MarkNotificationReadAPIView.as_view(), name='mark-notification-read'),
    path("categorieslist/", CategoryTreePublicView.as_view(), name="category-list"),
    #review apis
    path('reviews/', ReviewListCreateAPIView.as_view(), name='review-list-create'),
    path('reviews/<int:pk>/', ReviewDetailAPIView.as_view(), name='review-detail'),





]
