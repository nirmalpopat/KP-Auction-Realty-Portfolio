from django.contrib import admin
from .models import Property, PropertyMedia, UserProfile, UserProperty, UserActivityLog, InstagramPost


class PropertyMediaInline(admin.TabularInline):
    model = PropertyMedia
    extra = 0
    fields = ('media_type', 'storage_mode', 'url', 'fallback_url', 'description', 'is_primary', 'sort_order')


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    inlines = [PropertyMediaInline]
    list_display = (
        'auction_id',
        'bank_property_code',
        'title',
        'bank',
        'tenure_type',
        'possession_type',
        'reserve_price',
        'open_market_value',
        'discount_pct',
        'is_loan_available',
        'investment_score',
        'is_website_ready',
    )
    list_filter = (
        'is_website_ready',
        'asset_category',
        'possession_type',
        'tenure_type',
        'action_type',
        'is_loan_available',
        'bank',
        'city',
    )
    search_fields = (
        'auction_id',
        'property_id',
        'bank_property_code',
        'loan_customer_id',
        'title',
        'bank',
        'branch',
        'borrower',
        'sub_district',
        'description',
    )
    ordering = ('-investment_score', 'reserve_price')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Identifiers & Bank Institution', {
            'fields': (
                'property_id',
                'auction_id',
                'title',
                'bank',
                'branch',
                'service_provider',
                'contact_details',
                'primary_phone',
                'borrower',
            )
        }),
        ('Asset Classification & Possession', {
            'fields': (
                'asset_category',
                'property_type',
                'possession_type',
                'auction_type',
                'description',
            )
        }),
        ('Financial Terms & Dates', {
            'fields': (
                'price_text',
                'reserve_price',
                'emd_text',
                'emd_amount',
                'auction_date',
                'auction_start_date',
                'auction_end_date',
                'emd_deadline',
                'stamp_duty_est',
                'society_dues_est',
                'eviction_cost_est',
                'total_estimated_cost',
            )
        }),
        ('Media, Notices & Evidence (Zero-Download CDN Mode)', {
            'fields': (
                'image_storage_mode',
                'image_url',
                'real_photo_url',
                'notice_url',
                'local_notice_url',
                'detail_url',
                'photos',
                'auction_documents',
            )
        }),
        ('360° Deep Property, Borrower & Bank Intelligence', {
            'fields': (
                'bank_property_code',
                'loan_customer_id',
                'bank_hierarchy',
                'action_type',
                'tenure_type',
                'verified_area',
                'uds_area',
                'sub_district',
                'pincode',
                'open_market_value',
                'discount_pct',
                'is_loan_available',
                'loan_ltv_pct',
                'auto_extension_minutes',
                'official_bank_url',
                'statutory_notice_pdf',
                'authorised_officer',
                'site_inspection',
                'guarantors',
                'walkthrough_videos',
            )
        }),
        ('AI Due Diligence & Investment Scoring', {
            'fields': (
                'is_website_ready',
                'has_verified_photo',
                'investment_score',
                'ai_due_diligence',
                'created_at',
                'updated_at',
            )
        }),
    )


class UserPropertyInline(admin.TabularInline):
    model = UserProperty
    extra = 0
    fields = ('property', 'relationship_type', 'notes', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    inlines = [UserPropertyInline]
    list_display = (
        'mobile',
        'first_name',
        'last_name',
        'email',
        'dob',
        'role',
        'is_active',
        'created_at',
        'last_login_at',
    )
    list_filter = ('role', 'is_active', 'created_at')
    search_fields = ('mobile', 'first_name', 'last_name', 'email')
    readonly_fields = ('auth_token', 'created_at', 'last_login_at')


@admin.register(UserProperty)
class UserPropertyAdmin(admin.ModelAdmin):
    list_display = ('user', 'property', 'relationship_type', 'notes', 'created_at')
    list_filter = ('relationship_type', 'created_at')
    search_fields = ('user__mobile', 'user__first_name', 'user__last_name', 'property__auction_id', 'property__title')
    readonly_fields = ('created_at',)


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'property', 'search_query', 'action_label', 'duration_seconds', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__mobile', 'user__first_name', 'search_query', 'action_label', 'property__auction_id')
    readonly_fields = ('created_at',)


@admin.register(InstagramPost)
class InstagramPostAdmin(admin.ModelAdmin):
    list_display = (
        'property_code',
        'title',
        'bank',
        'city',
        'media_type',
        'status',
        'auction_end_date',
        'auction_completed_at',
        'instagram_media_id',
        'published_at'
    )
    list_filter = ('status', 'media_type', 'bank', 'city', 'published_at', 'auction_completed_at')
    search_fields = ('property_code', 'title', 'bank', 'city', 'instagram_media_id')
    readonly_fields = ('published_at', 'updated_at', 'auction_completed_at', 'completion_comment_id')



