from protos import execution_pb2, execution_pb2_grpc
from google.protobuf.timestamp_pb2 import Timestamp
from datetime import timezone,datetime
import pytest




def test_contents_have_correct_attributes():
    assert hasattr(execution_pb2, "ExecutionRequest")
    assert hasattr(execution_pb2, "ExecutionResponse")
    assert hasattr(execution_pb2, "ExecutionError")
    assert hasattr(execution_pb2, "ExecutionStatus")

    assert hasattr(execution_pb2_grpc,"ExecutionServiceServicer")
    assert hasattr(execution_pb2_grpc, "ExecutionService")
    assert hasattr(execution_pb2_grpc,"ExecutionServiceStub")



def test_execution_process():
    
    normal = datetime.now(timezone.utc)
    google_one = Timestamp()
    google_one.FromDatetime(normal)
    
    request = execution_pb2.ExecutionRequest(
        strategy_id = "testing",
        order_id = 67,
        weights = {"BTC/USD": "0.6", "ETH/USD":"0.4"},
        timestamp = google_one
    )

    request_serialized = request.SerializeToString()

    deserialized_request = execution_pb2.ExecutionRequest.FromString(request_serialized)

    assert deserialized_request == request
    assert deserialized_request.HasField("timestamp")

    assert deserialized_request.order_id == 67 
    assert deserialized_request.strategy_id == "testing"
    assert deserialized_request.weights == {"BTC/USD": "0.6", "ETH/USD":"0.4"}


def test_requests_keep_precision():
    request = execution_pb2.ExecutionRequest(
        strategy_id = "Testing_precision",
        order_id = 100,
        weights = {"BTC/USD":"0.123456767676789000"}
    )

    converted = request.SerializeToString()
    deserialized_request = execution_pb2.ExecutionRequest.FromString(converted)

    assert deserialized_request.weights["BTC/USD"] == "0.123456767676789000"


def test_bad_request_raises():
    with pytest.raises(TypeError):
        request = execution_pb2.ExecutionRequest(
            strategy_id = "test_wrong_type",
            order_id = float(10000),
            weights = {"BTC/USD":"0.123456767676789000"}
        )


def test_bad_request_raises_in_dict():
    with pytest.raises(TypeError):
        request = execution_pb2.ExecutionRequest(
            strategy_id = "test_wrong_type",
            order_id = "100",
            weights = {"BTC/USD":float(0.123456767676789000)}
        )

def test_make_response():
    response = execution_pb2.ExecutionResponse(
        order_id = 1000,
        status = execution_pb2.EXECUTION_STATUS_ACCEPTED,        
    )

    serialized = response.SerializeToString()
    deserialized = execution_pb2.ExecutionResponse.FromString(serialized)

    assert deserialized.order_id == 1000
    assert deserialized.status == execution_pb2.EXECUTION_STATUS_ACCEPTED


def test_make_bad_response():
    with pytest.raises(TypeError):
        response = execution_pb2.ExecutionResponse(
                order_id = float(1000),
                status = execution_pb2.EXECUTION_STATUS_ACCEPTED,        
            )


def test_empty_response_uses_not_defined():
    response = execution_pb2.ExecutionResponse()

    assert response.status == execution_pb2.EXECUTION_STATUS_NOT_DEFINED
