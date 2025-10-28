from typing import Tuple, Optional, Dict, Any, List
from fastapi import Request, Response
from fastapi.responses import JSONResponse
import json
import dicttoxml
import xmltodict
from fhir.resources import get_fhir_model_class
from .error_handling import FHIROperationError, FHIRIssueSeverity, FHIRIssueType

class ContentType:
    """Constants for FHIR content types"""
    FHIR_JSON = "application/fhir+json"
    FHIR_XML = "application/fhir+xml"
    JSON = "application/json"
    XML = "application/xml"
    
    @classmethod
    def supported_types(cls) -> List[str]:
        """Get list of supported MIME types"""
        return [cls.FHIR_JSON, cls.FHIR_XML, cls.JSON, cls.XML]

class XMLResponse(Response):
    """Custom XML response class for FHIR XML content"""
    media_type = "application/xml"

    def __init__(
        self,
        content: Any,
        status_code: int = 200,
        headers: Optional[Dict[str, str]] = None,
        media_type: Optional[str] = None,
    ) -> None:
        super().__init__(
            content=dicttoxml.dicttoxml(content) if isinstance(content, dict) else content,
            status_code=status_code,
            headers=headers,
            media_type=media_type or self.media_type,
        )

class FHIRContentNegotiator:
    """FHIR content negotiation handler for processing requests and responses.
    
    This class handles content negotiation for FHIR resources, supporting both JSON
    and XML formats in their FHIR-specific and standard variants. It follows the
    FHIR specification for content negotiation rules.
    """
    
    # Use ContentType constants
    FHIR_JSON_MIME = ContentType.FHIR_JSON
    FHIR_XML_MIME = ContentType.FHIR_XML
    JSON_MIME = ContentType.JSON
    XML_MIME = ContentType.XML
    
    SUPPORTED_MIME_TYPES = set(ContentType.supported_types())
    
    @classmethod
    def _get_preferred_mime_type(cls, accept_header: Optional[str]) -> str:
        """Get preferred MIME type from Accept header"""
        if not accept_header:
            return cls.FHIR_JSON_MIME
            
        # Split and clean accept header values
        accepted_types = [
            mime.split(";")[0].strip()
            for mime in accept_header.split(",")
        ]
        
        # Check for any supported MIME type
        for mime in accepted_types:
            if mime in cls.SUPPORTED_MIME_TYPES:
                return mime
                
        # Default to FHIR JSON if no supported type found
        return cls.FHIR_JSON_MIME
    
    @classmethod
    def negotiate_response(
        cls,
        request: Request,
        data: Dict[str, Any],
        status_code: int = 200
    ) -> Response:
        """Negotiate response format based on Accept header.
        
        Args:
            request: The FastAPI request object containing headers
            data: The FHIR resource data to serialize
            status_code: The HTTP status code (default: 200)
            
        Returns:
            Response object with negotiated content type
            
        Raises:
            FHIROperationError: If serialization fails
        """
        accept = request.headers.get("accept")
        mime_type = cls._get_preferred_mime_type(accept)
        
        try:
            # Add FHIR version header
            headers = {"FHIR-Version": "4.3.0"}
            
            # Handle XML response
            if mime_type in {cls.FHIR_XML_MIME, cls.XML_MIME}:
                xml_data = dicttoxml.dicttoxml(
                    data,
                    custom_root='resource',
                    attr_type=False,
                    item_func=lambda x: x if x.endswith('Entry') else x.lower()
                )
                return XMLResponse(
                    content=xml_data,
                    headers=headers,
                    media_type=mime_type,
                    status_code=status_code
                )
            
            # JSON response for both FHIR+JSON and regular JSON
            return JSONResponse(
                content=data,
                headers=headers,
                media_type=mime_type,
                status_code=status_code
            )
        except Exception as e:
            raise FHIROperationError(
                status_code=500,
                severity=FHIRIssueSeverity.ERROR,
                code=FHIRIssueType.PROCESSING,
                diagnostics=f"Failed to serialize response: {str(e)}"
            )

    @classmethod
    async def parse_request_content(
        cls,
        request: Request
    ) -> Tuple[Dict[str, Any], str]:
        """Parse incoming request content"""
        content_type = request.headers.get("content-type", cls.FHIR_JSON_MIME)
        mime_type = content_type.split(";")[0].strip()
        
        if mime_type not in cls.SUPPORTED_MIME_TYPES:
            raise FHIROperationError(
                status_code=415,
                severity=FHIRIssueSeverity.ERROR,
                code=FHIRIssueType.NOT_SUPPORTED,
                diagnostics=f"Unsupported media type: {mime_type}"
            )
            
        try:
            body = await request.body()
            
            if mime_type in {cls.FHIR_XML_MIME, cls.XML_MIME}:
                # Parse XML to dict
                data = xmltodict.parse(
                    body,
                    attr_prefix='',
                    cdata_key='value'
                )
                # Extract resource from root element if present
                if 'resource' in data:
                    data = data['resource']
                return data, mime_type
                
            # Parse JSON formats
            data = json.loads(body)
            return data, mime_type
            
        except Exception as e:
            raise FHIROperationError(
                status_code=400,
                severity=FHIRIssueSeverity.ERROR,
                code=FHIRIssueType.INVALID,
                diagnostics=f"Failed to parse request content: {str(e)}"
            )