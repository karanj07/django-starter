   jQuery(document).ready(function () {
      const examStartTime = new Date("{{ exam_start_time }}").getTime();
      const examEndTime = new Date("{{ exam_end_time }}").getTime();
      let attemptedCount = 0;
      let timerInterval = null;
      let currentQuestionIndex = 0;

      let totalQuestions = 10;
      let isLastSlide = false;

      function saveAnswer(questionId, answerChoice) {
          const isSkipped = answerChoice ? false: true;
          $.ajax({
              url: "/save-answer/",
              type: "POST",
              data: JSON.stringify({
                  question_id: questionId,
                  answer_choice: (answerChoice || ""),
                  is_skipped: isSkipped
              }),
              headers: { "X-CSRFToken": "{{ csrf_token }}" },
              contentType: "application/json",
              success: function(response) {
                  //console.log("Answer saved:", response);
                  if (!isSkipped) {
                      attemptedCount++;
                      $("#attempted-count").text(attemptedCount);
                  }
              },
              error: function(xhr) {
                  console.error("Error saving answer:", xhr.responseText);
              }
          });
      }


      function updateTimer() {
        const nowTime = new Date().getTime();
        if (nowTime < examStartTime) {
          jQuery("#status-message").text("Test will commence shortly...");
          return;
        }
        if (nowTime > examEndTime) {
          jQuery("#status-message").text("Test time has completed. Please wait for results...");
          clearInterval(timerInterval);
          return;
        }

        jQuery("#exam-status, #timer-container, #question-section").removeClass("d-none");

        let timeLeft = Math.floor((examEndTime - nowTime) / 1000);
        let hours = Math.floor(timeLeft / 3600);
        let minutes = Math.floor((timeLeft % 3600) / 60);
        let seconds = timeLeft % 60;
        jQuery("#timer").text(`${hours}:${minutes}:${seconds}`);
      }

     
      jQuery(".question-slider").slick({
        infinite: false,
        //prevArrow: jQuery(".prev-question"),
       // nextArrow: jQuery(".next-question"),
      });

      jQuery(".next-question").on("click", function (e) {
            e.preventDefault();
            var questionId = $(".slick-active.question-slide").data("ques");
            var answerChoice = $(".slick-active input.answer-option:checked").val();
            //console.log(answerChoice);
            saveAnswer(questionId, answerChoice); // save the answer to database
            jQuery(".question-slider").slick("slickNext");
      });

      jQuery(".prev-question").on("click", function () {
         jQuery(".question-slider").slick("slickPrev");
      });

      jQuery(".question-slider").on("afterChange", function(event, slick, currentSlide) {
          currentQuestionIndex = currentSlide;
          isLastSlide = currentQuestionIndex === totalQuestions - 1;

          if(currentQuestionIndex != 0){
             jQuery(".prev-question").removeClass("hide");
          }else{
            jQuery(".prev-question").addClass("hide");
          }
          
          if (isLastSlide) {
              $(".next-question").addClass("hide");
              $(".submit-test").removeClass("hide");
          }else{
              $(".next-question").removeClass("hide");
              $(".submit-test").addClass("hide"); 
          }
      });

      updateTimer();
      timerInterval = setInterval(updateTimer, 1000);
    });