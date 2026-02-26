"""StaticWebsite construct for deploying S3 + CloudFront with optional custom domain."""

from dataclasses import dataclass
from pathlib import Path

from aws_cdk import RemovalPolicy
from aws_cdk import aws_certificatemanager as acm
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_cloudfront_origins as origins
from aws_cdk import aws_route53 as route53
from aws_cdk import aws_route53_targets as targets
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_s3_deployment as s3deploy
from aws_cdk import aws_wafv2 as wafv2
from constructs import Construct


@dataclass
class StaticWebsiteConfig:
    """Configuration for StaticWebsite construct.

    Attributes:
        source_path: Path to the frontend distribution folder
        hosted_zone_name: Optional Route53 hosted zone name (e.g., "example.com")
        record_name: Optional subdomain record name (e.g., "www" or "" for apex)
        enable_waf: Enable AWS WAF with managed rule groups (default: True)
    """

    source_path: Path
    hosted_zone_name: str | None = None
    record_name: str | None = None
    enable_waf: bool = False

    def __post_init__(self) -> None:
        """Validate configuration after initialization.

        Raises:
            ValueError: If validation fails
        """
        # Validate both or neither
        if (self.hosted_zone_name is None) != (self.record_name is None):
            raise ValueError(
                "Both hosted_zone_name and record_name must be provided together, "
                "or both must be None"
            )

        # Validate source_path
        if not self.source_path.exists():
            raise ValueError(f"Source path does not exist: {self.source_path}")

    @property
    def domain_name(self) -> str | None:
        """Construct full domain name from hosted_zone_name and record_name.

        Returns:
            Full domain name if custom domain is configured, None otherwise.
            Examples:
                - record_name="app", hosted_zone_name="example.com" -> "app.example.com"
                - record_name="", hosted_zone_name="example.com" -> "example.com"
        """
        if self.hosted_zone_name is None:
            return None

        if self.record_name:
            return f"{self.record_name}.{self.hosted_zone_name}"
        return self.hosted_zone_name

    @property
    def has_custom_domain(self) -> bool:
        """Check if custom domain is configured.

        Returns:
            True if both hosted_zone_name and record_name are provided, False otherwise.
        """
        return self.hosted_zone_name is not None


class StaticWebsite(Construct):
    """CDK construct for deploying a static website with S3 and CloudFront.

    This construct creates:
    - S3 bucket with security best practices
    - CloudFront distribution with Origin Access Identity
    - Optional AWS WAF with managed rule groups
    - Optional custom domain with ACM certificate and Route53 records
    - S3 deployment for automatic content updates

    Example:
        Basic usage without custom domain:
        ```python
        website = StaticWebsite(
            self,
            "Website",
            config=StaticWebsiteConfig(
                source_path=Path("frontend/dist")
            )
        )
        ```

        With custom domain and WAF:
        ```python
        website = StaticWebsite(
            self,
            "Website",
            config=StaticWebsiteConfig(
                source_path=Path("frontend/dist"),
                hosted_zone_name="example.com",
                record_name="app",
                enable_waf=True
            )
        )
        ```
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        config: StaticWebsiteConfig,
    ) -> None:
        """Initialize the StaticWebsite construct.

        Args:
            scope: The scope in which to define this construct
            construct_id: The scoped construct ID
            config: Configuration for the static website

        Raises:
            ValueError: If configuration validation fails
        """
        super().__init__(scope, construct_id)

        self.config = config

        # Create S3 bucket with security settings
        self._bucket = self._create_bucket()

        # Create Origin Access Identity and grant permissions
        oai = self._create_origin_access_identity()

        # Create WAF if enabled
        web_acl = None
        if self.config.enable_waf:
            web_acl = self._create_waf()

        # Setup custom domain resources if configured
        certificate = None
        hosted_zone = None
        if self.config.has_custom_domain:
            hosted_zone = self._lookup_hosted_zone()
            certificate = self._create_certificate(hosted_zone)

        # Create CloudFront distribution
        self._distribution = self._create_distribution(oai, certificate, web_acl)

        # Create Route53 records if custom domain is configured
        if self.config.has_custom_domain and hosted_zone:
            self._create_route53_records(hosted_zone)

        # Deploy static content to S3
        self._deployment = self._create_s3_deployment()

    @property
    def bucket(self) -> s3.Bucket:
        """Get the S3 bucket hosting the static website.

        Returns:
            The S3 bucket instance

        Raises:
            RuntimeError: If bucket has not been created yet
        """
        if self._bucket is None:
            raise RuntimeError("Bucket has not been created yet")
        return self._bucket

    @property
    def distribution(self) -> cloudfront.Distribution:
        """Get the CloudFront distribution.

        Returns:
            The CloudFront distribution instance

        Raises:
            RuntimeError: If distribution has not been created yet
        """
        if self._distribution is None:
            raise RuntimeError("Distribution has not been created yet")
        return self._distribution

    @property
    def website_url(self) -> str:
        """Get the website URL.

        Returns:
            Custom domain if configured, otherwise CloudFront domain name
        """
        if self.config.domain_name:
            return f"https://{self.config.domain_name}"
        return f"https://{self.distribution.distribution_domain_name}"

    @property
    def deployment(self) -> s3deploy.BucketDeployment:
        """Get the S3 bucket deployment.

        Returns:
            The S3 bucket deployment instance

        Raises:
            RuntimeError: If deployment has not been created yet
        """
        if self._deployment is None:
            raise RuntimeError("Deployment has not been created yet")
        return self._deployment

    def _create_bucket(self) -> s3.Bucket:
        """Create S3 bucket with security settings.

        Returns:
            The created S3 bucket
        """
        bucket = s3.Bucket(
            self,
            "Bucket",
            enforce_ssl=True,
            versioned=True,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )
        return bucket

    def _create_origin_access_identity(self) -> cloudfront.OriginAccessIdentity:
        """Create Origin Access Identity and grant read permissions.

        Returns:
            The created Origin Access Identity
        """
        oai = cloudfront.OriginAccessIdentity(
            self,
            "OAI",
            comment=f"OAI for {self.node.path}",
        )

        # Grant read permissions to OAI
        self._bucket.grant_read(oai)

        return oai

    def _lookup_hosted_zone(self) -> route53.IHostedZone:
        """Lookup existing Route53 hosted zone.

        Returns:
            The hosted zone instance

        Raises:
            Exception: If hosted zone is not found (during CDK synthesis)
        """
        return route53.HostedZone.from_lookup(
            self,
            "HostedZone",
            domain_name=self.config.hosted_zone_name,
        )

    def _create_certificate(self, hosted_zone: route53.IHostedZone) -> acm.ICertificate:
        """Create ACM certificate in us-east-1 with DNS validation.

        CloudFront requires certificates to be in us-east-1 region.
        Uses DnsValidatedCertificate to ensure certificate is created in us-east-1.

        Note: DnsValidatedCertificate is deprecated but remains the simplest and most
        reliable way to create certificates in us-east-1 for CloudFront distributions.
        The alternative (Certificate with cross-region stacks) is more complex.

        Args:
            hosted_zone: The Route53 hosted zone for DNS validation

        Returns:
            The created ACM certificate in us-east-1
        """
        certificate = acm.DnsValidatedCertificate(
            self,
            "Certificate",
            domain_name=self.config.domain_name,
            hosted_zone=hosted_zone,
            region="us-east-1",
        )
        return certificate

    def _create_distribution(
        self,
        oai: cloudfront.OriginAccessIdentity,
        certificate: acm.Certificate | None = None,
        web_acl: wafv2.CfnWebACL | None = None,
    ) -> cloudfront.Distribution:
        """Create CloudFront distribution with S3 origin.

        Args:
            oai: Origin Access Identity for S3 access
            certificate: Optional ACM certificate for custom domain
            web_acl: Optional WAF Web ACL

        Returns:
            The created CloudFront distribution
        """
        # Create S3 origin with OAI
        s3_origin = origins.S3Origin(
            self._bucket,
            origin_access_identity=oai,
        )

        # Configure error responses for SPA routing
        error_responses = [
            cloudfront.ErrorResponse(
                http_status=404,
                response_http_status=200,
                response_page_path="/index.html",
            ),
            cloudfront.ErrorResponse(
                http_status=403,
                response_http_status=200,
                response_page_path="/index.html",
            ),
        ]

        # Build distribution properties
        distribution_props = {
            "default_behavior": cloudfront.BehaviorOptions(
                origin=s3_origin,
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
            ),
            "default_root_object": "index.html",
            "error_responses": error_responses,
        }

        # Add custom domain configuration if provided
        if self.config.has_custom_domain and certificate:
            distribution_props["domain_names"] = [self.config.domain_name]
            distribution_props["certificate"] = certificate

        # Add WAF if provided
        if web_acl:
            distribution_props["web_acl_id"] = web_acl.attr_arn

        # Create CloudFront distribution
        distribution = cloudfront.Distribution(
            self,
            "Distribution",
            **distribution_props,
        )

        return distribution

    def _create_route53_records(self, hosted_zone: route53.IHostedZone) -> None:
        """Create Route53 A and AAAA records pointing to CloudFront.

        Args:
            hosted_zone: The Route53 hosted zone for the records
        """
        # Create CloudFront target
        target = route53.RecordTarget.from_alias(
            targets.CloudFrontTarget(self._distribution)
        )

        # Create A record (IPv4)
        route53.ARecord(
            self,
            "ARecord",
            zone=hosted_zone,
            record_name=self.config.record_name if self.config.record_name else None,
            target=target,
        )

        # Create AAAA record (IPv6)
        route53.AaaaRecord(
            self,
            "AAAARecord",
            zone=hosted_zone,
            record_name=self.config.record_name if self.config.record_name else None,
            target=target,
        )

    def _create_waf(self) -> wafv2.CfnWebACL:
        """Create AWS WAF with managed rule groups.

        Includes:
        - AWSManagedRulesCommonRuleSet (OWASP Top 10) - Free
        - AWSManagedRulesKnownBadInputsRuleSet (CVEs) - Free
        - AWSManagedRulesAmazonIpReputationList (Bad IPs) - $10/month
        - AWSManagedRulesAnonymousIpList (VPN/Tor) - $10/month
        - AWSManagedRulesBotControlRuleSet (Bot detection) - $10/month + usage
        - AWSManagedRulesSQLiRuleSet (SQL injection) - $10/month

        Returns:
            The created WAF Web ACL
        """
        web_acl = wafv2.CfnWebACL(
            self,
            "WebACL",
            default_action=wafv2.CfnWebACL.DefaultActionProperty(allow={}),
            scope="CLOUDFRONT",
            visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                cloud_watch_metrics_enabled=True,
                metric_name="WebACL",
                sampled_requests_enabled=True,
            ),
            rules=[
                # 1. Core Rule Set (OWASP Top 10)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesCommonRuleSet",
                    priority=1,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesCommonRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesCommonRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 2. Known Bad Inputs (CVEs)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesKnownBadInputsRuleSet",
                    priority=2,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesKnownBadInputsRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesKnownBadInputsRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 3. IP Reputation List
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesAmazonIpReputationList",
                    priority=3,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesAmazonIpReputationList",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesAmazonIpReputationList",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 4. Anonymous IP List (VPN/Tor)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesAnonymousIpList",
                    priority=4,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesAnonymousIpList",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesAnonymousIpList",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 5. Bot Control
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesBotControlRuleSet",
                    priority=5,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesBotControlRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesBotControlRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 6. SQL Injection Protection
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesSQLiRuleSet",
                    priority=6,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesSQLiRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesSQLiRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 7. Rate Limiting: 2000 requests per 5 minutes per IP
                wafv2.CfnWebACL.RuleProperty(
                    name="RateLimitRule",
                    priority=7,
                    action=wafv2.CfnWebACL.RuleActionProperty(block={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        rate_based_statement=wafv2.CfnWebACL.RateBasedStatementProperty(
                            limit=2000,
                            aggregate_key_type="IP",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="RateLimitRule",
                        sampled_requests_enabled=True,
                    ),
                ),
            ],
        )
        return web_acl

    def _create_waf(self) -> wafv2.CfnWebACL:
        """Create AWS WAF with managed rule groups.

        Includes:
        - AWSManagedRulesCommonRuleSet (OWASP Top 10) - Free
        - AWSManagedRulesKnownBadInputsRuleSet (CVEs) - Free
        - AWSManagedRulesAmazonIpReputationList (Bad IPs) - $10/month
        - AWSManagedRulesAnonymousIpList (VPN/Tor) - $10/month
        - AWSManagedRulesBotControlRuleSet (Bot detection) - $10/month + usage
        - AWSManagedRulesSQLiRuleSet (SQL injection) - $10/month

        Returns:
            The created WAF Web ACL
        """
        web_acl = wafv2.CfnWebACL(
            self,
            "WebACL",
            default_action=wafv2.CfnWebACL.DefaultActionProperty(allow={}),
            scope="CLOUDFRONT",
            visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                cloud_watch_metrics_enabled=True,
                metric_name="WebACL",
                sampled_requests_enabled=True,
            ),
            rules=[
                # 1. Core Rule Set (OWASP Top 10)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesCommonRuleSet",
                    priority=1,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesCommonRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesCommonRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 2. Known Bad Inputs (CVEs)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesKnownBadInputsRuleSet",
                    priority=2,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesKnownBadInputsRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesKnownBadInputsRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 3. IP Reputation List
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesAmazonIpReputationList",
                    priority=3,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesAmazonIpReputationList",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesAmazonIpReputationList",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 4. Anonymous IP List (VPN/Tor)
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesAnonymousIpList",
                    priority=4,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesAnonymousIpList",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesAnonymousIpList",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 5. Bot Control
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesBotControlRuleSet",
                    priority=5,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesBotControlRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesBotControlRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 6. SQL Injection Protection
                wafv2.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesSQLiRuleSet",
                    priority=6,
                    override_action=wafv2.CfnWebACL.OverrideActionProperty(none={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=wafv2.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesSQLiRuleSet",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="AWSManagedRulesSQLiRuleSet",
                        sampled_requests_enabled=True,
                    ),
                ),
                # 7. Rate Limiting: 2000 requests per 5 minutes per IP
                wafv2.CfnWebACL.RuleProperty(
                    name="RateLimitRule",
                    priority=7,
                    action=wafv2.CfnWebACL.RuleActionProperty(block={}),
                    statement=wafv2.CfnWebACL.StatementProperty(
                        rate_based_statement=wafv2.CfnWebACL.RateBasedStatementProperty(
                            limit=2000,
                            aggregate_key_type="IP",
                        )
                    ),
                    visibility_config=wafv2.CfnWebACL.VisibilityConfigProperty(
                        cloud_watch_metrics_enabled=True,
                        metric_name="RateLimitRule",
                        sampled_requests_enabled=True,
                    ),
                ),
            ],
        )
        return web_acl

    def _create_s3_deployment(self) -> s3deploy.BucketDeployment:
        """Deploy static content to S3 bucket with CloudFront invalidation.

        Returns:
            The created S3 bucket deployment
        """
        deployment = s3deploy.BucketDeployment(
            self,
            "Deployment",
            sources=[s3deploy.Source.asset(str(self.config.source_path))],
            destination_bucket=self._bucket,
            distribution=self._distribution,
            distribution_paths=["/*"],
        )
        return deployment
