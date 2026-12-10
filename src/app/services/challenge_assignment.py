# Copyright (c) 2025 AccelByte Inc. All Rights Reserved.
# This is licensed software from AccelByte Inc, for limitations
# and restrictions contact your company contract manager.

import random
from logging import Logger
from typing import Optional

from grpc import ServicerContext, StatusCode

from accelbyte_py_sdk import AccelByteSDK

import observability as obs

from assignment_function_pb2 import (
    DESCRIPTOR,
    AssignmentRequest,
    AssignmentResponse,
)
from assignment_function_pb2_grpc import AssignmentFunctionServicer


class AsyncChallengeAssignmentService(AssignmentFunctionServicer):
    full_name: str = DESCRIPTOR.services_by_name["AssignmentFunction"].full_name

    def __init__(self, sdk: Optional[AccelByteSDK] = None, logger: Optional[Logger] = None) -> None:
        self.sdk = sdk
        self.logger = logger

    async def Assign(
            self, request: AssignmentRequest, context: ServicerContext
    ) -> AssignmentResponse:
        # Annotate the gRPC SERVER span with the request's identity, which instrumentation cannot know.
        span = obs.current_span()
        span.set_attribute(obs.attributes.AGS_NAMESPACE, request.namespace)
        span.set_attribute(obs.attributes.AGS_USER_ID, request.userId)

        response = AssignmentResponse()

        if len(request.goals) == 0:
            code: StatusCode = StatusCode.INVALID_ARGUMENT
            details: str = "No active goals is available to be assigned."
            await context.abort(code=code, details=details)

        response.namespace = request.namespace
        response.userId = request.userId

        random_index = random.randint(0, len(request.goals) - 1)
        goal = request.goals[random_index]

        response.assignedGoals.append(goal)

        return response
